"""Security-specific repository checks.

These tests enforce the repo's security invariants so they cannot regress
silently: no tracked file may carry a credential-like pattern or a
machine-local path, CI must stay least-privilege, and core policy files must
exist.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent

TRACKED = subprocess.check_output(["git", "ls-files"], cwd=REPO, text=True).splitlines()
TEXT_SUFFIXES = {
    ".md",
    ".py",
    ".yml",
    ".yaml",
    ".txt",
    ".toml",
    ".json",
    ".cff",
    ".example",
    ".editorconfig",
}

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"sk-ant-[A-Za-z0-9_-]{16,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"hf_[A-Za-z0-9]{20,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)postgres(ql)?://[^:\s/'\"]+:[^@\s/'\"]+@"),
    re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{20,}"),
]


def _fragments():
    # Built from parts so this test file never contains the literals itself.
    return [
        "C:" + "\\Users\\",
        "ALL" + " PROJECTS",
        "ghanendrasahu" + "2911",
        "/Users/" + "ghane",
    ]


FORBIDDEN_FRAGMENTS = _fragments()


def _tracked_text_files():
    for f in TRACKED:
        p = REPO / f
        if p.suffix.lower() in TEXT_SUFFIXES or p.name in {
            ".gitignore",
            ".gitattributes",
            "LICENSE",
        }:
            yield f, p.read_text(encoding="utf-8", errors="ignore")


@pytest.mark.parametrize("pattern", SECRET_PATTERNS, ids=lambda p: p.pattern[:40])
def test_no_secret_patterns(pattern):
    offenders = [f for f, text in _tracked_text_files() if pattern.search(text)]
    assert not offenders, f"secret-like pattern found in: {offenders}"


@pytest.mark.parametrize("fragment", FORBIDDEN_FRAGMENTS, ids=lambda s: s[:30])
def test_no_machine_local_fragments(fragment):
    offenders = [f for f, text in _tracked_text_files() if fragment in text]
    assert not offenders, f"machine-local fragment {fragment!r} found in: {offenders}"


def test_env_files_gitignored():
    gi = (REPO / ".gitignore").read_text(encoding="utf-8")
    for need in (".env", "*.pem", "*.key"):
        assert need in gi


def test_ci_workflow_least_privilege():
    wf = (REPO / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
    assert "contents: read" in wf, "workflow must declare least-privilege permissions"


def test_all_workflows_declare_permissions():
    for path in sorted((REPO / ".github" / "workflows").glob("*.yml")):
        text = path.read_text(encoding="utf-8")
        assert re.search(r"(?m)^permissions:\s*$", text), (
            f"{path.name}: missing top-level permissions block"
        )
        assert "write-all" not in text, f"{path.name}: write-all permissions"


def test_actions_are_pinned_to_full_shas():
    uses = re.compile(r"uses:\s*([^\s#]+)")
    for path in sorted((REPO / ".github" / "workflows").glob("*.yml")):
        for target in uses.findall(path.read_text(encoding="utf-8")):
            if target.startswith("./"):
                continue
            assert re.fullmatch(r"[^@]+@[0-9a-f]{40}", target), (
                f"{path.name}: action not pinned to a full commit SHA: {target}"
            )


def test_security_policy_present():
    assert (REPO / "SECURITY.md").exists()


def test_no_absolute_personal_paths_in_docs():
    for f, text in _tracked_text_files():
        if f.startswith("docs/") or f.endswith(".md"):
            assert "C:\\Users\\" not in text
            assert "/home/ghane" not in text


def _direct_string_display_elements(tree, source):
    """Yield the source span of direct string-literal elements of
    list/set/tuple displays.

    CodeQL's ``py/implicit-string-concatenation-in-list`` fires when such an
    element is formed by implicitly concatenating two or more string
    literals. CPython folds ``"a" "b"`` into one ``ast.Constant``, so the AST
    alone cannot see the split; the token stream can.

    The span is ``(start_line, start_col, end_line, end_col)`` so that a
    token on the element's last line but *after* it (a trailing comma or a
    closing bracket) is not mistaken for part of the element.

    ``ast`` reports ``col_offset`` as a UTF-8 **byte** offset while
    ``tokenize`` reports **character** offsets. The two only agree for
    ASCII-only lines, so the byte offsets are converted to character
    offsets here; otherwise a non-ASCII string earlier on the line shifts
    every later column and the guard reports false positives/negatives.
    """
    import ast

    lines = source.splitlines()

    def char_col(lineno: int, byte_col: int) -> int:
        """Convert a UTF-8 byte column to a character column."""
        if lineno - 1 >= len(lines):
            return byte_col
        raw = lines[lineno - 1].encode("utf-8")[:byte_col]
        try:
            return len(raw.decode("utf-8"))
        except UnicodeDecodeError:  # pragma: no cover - mid-character offset
            return len(raw.decode("utf-8", errors="replace"))

    class Visitor(ast.NodeVisitor):
        def __init__(self):
            self.elements = []

        def _record(self, node):
            for element in getattr(node, "elts", []):
                if isinstance(element, ast.Constant) and isinstance(element.value, str):
                    self.elements.append(
                        (
                            element.lineno,
                            char_col(element.lineno, element.col_offset),
                            element.end_lineno,
                            char_col(element.end_lineno, element.end_col_offset),
                        )
                    )

        def visit_List(self, node):
            self._record(node)
            self.generic_visit(node)

        def visit_Set(self, node):
            self._record(node)
            self.generic_visit(node)

        def visit_Tuple(self, node):
            self._record(node)
            self.generic_visit(node)

    visitor = Visitor()
    visitor.visit(tree)
    return visitor.elements


def _pos_at_or_after(a, b):
    """True when position a is at or after position b."""
    return a[0] > b[0] or (a[0] == b[0] and a[1] >= b[1])


def _pos_at_or_before(a, b):
    """True when position a is at or before position b."""
    return a[0] < b[0] or (a[0] == b[0] and a[1] <= b[1])


def _find_implicit_concat_offenders(source: str):
    """Return the offending spans of implicit string concatenation inside a
    list/set/tuple display.

    A direct string-literal element is by definition exactly ONE string
    literal. CPython folds ``"a" "b"`` into a single ``ast.Constant``, so an
    element whose source span contains two or more STRING tokens is an
    implicit concatenation. The span test is positional, not line-based, so
    a trailing comma or closing bracket on the same line is excluded.
    """
    import ast
    import io
    import tokenize

    try:
        tree = ast.parse(source)
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (SyntaxError, tokenize.TokenError):  # pragma: no cover
        return []

    strings = [t for t in tokens if t.type == tokenize.STRING]
    if not strings:
        return []

    offenders = []
    for start_line, start_col, end_line, end_col in _direct_string_display_elements(
        tree, source
    ):
        span_start = (start_line, start_col)
        span_end = (end_line, end_col)
        inside = [
            t
            for t in strings
            if _pos_at_or_after(t.start, span_start)
            and _pos_at_or_before(t.end, span_end)
        ]
        if len(inside) >= 2:
            offenders.append(
                (
                    inside[0].start[0],
                    inside[-1].end[0],
                    "".join(t.string for t in inside)[:60],
                )
            )
    return offenders


def test_no_implicit_string_concatenation_in_list_literals():
    """Guard the CodeQL rule py/implicit-string-concatenation-in-list.

    A string literal that is one element of a list/set/tuple display and is
    built by implicit concatenation is almost always a missing comma. Use an
    explicit ``+`` instead.
    """
    offenders: list[str] = []
    for rel in TRACKED:
        if not rel.endswith(".py"):
            continue
        path = REPO / rel
        if not path.is_file():
            continue
        source = path.read_text(encoding="utf-8")
        for start, end, text in _find_implicit_concat_offenders(source):
            offenders.append(f"{rel}:{start}-{end} {text!r}")
    assert not offenders, "implicit string concatenation in a list element:\n" + (
        "\n".join(offenders)
    )


def test_implicit_concat_detector_catches_every_form():
    """The guard above must not have false negatives.

    Each case here is an implicit concatenation inside a list/set/tuple
    display and must be reported. If the detector's logic regresses, this
    test fails before the repo-wide guard silently passes.
    """
    cases = {
        "single line list": 'x = ["a" "b"]\n',
        "single line list with comma": 'x = ["a" "b",]\n',
        "single line set": 'x = {"a" "b"}\n',
        "single line tuple": 'x = ("a" "b",)\n',
        "two lines": 'x = [\n    "a"\n    "b",\n]\n',
        "three lines": 'x = [\n    "a"\n    "b"\n    "c",\n]\n',
        "leading whitespace": 'x = [\n        "a"\n        "b",\n]\n',
        # Non-ASCII before the element: ast reports UTF-8 byte columns while
        # tokenize reports character columns. Without converting the byte
        # offsets these two would be missed.
        "non-ascii before element": 'x = ["\u00e9", "a" "b"]\n',
        "cjk before element": 'x = ["\u65e5\u672c\u8a9e", "a" "b"]\n',
        "emoji before element": 'x = ["\U0001f600", "a" "b"]\n',
    }
    for label, source in cases.items():
        offenders = _find_implicit_concat_offenders(source)
        assert offenders, f"detector missed: {label} ({source!r})"

    # Negative controls: these must NOT be reported.
    negatives = {
        "single literal": 'x = ["ab"]\n',
        "explicit plus": 'x = ["a" + "b"]\n',
        "comma separated": 'x = ["a", "b"]\n',
        "f-string": 'x = [f"a{1}b"]\n',
        "not in a list": 'x = "a" "b"\n',
        "call argument": 'f("a" "b")\n',
        # Non-ASCII earlier on the line must not shift the element's span
        # and make an unrelated later element look concatenated.
        "non-ascii then separate": 'x = ["\u65e5\u672c\u8a9e", "a"]\n',
        "non-ascii then separate same line": 'x = ["\u00e9", "a", "b"]\n',
    }
    for label, source in negatives.items():
        offenders = _find_implicit_concat_offenders(source)
        assert not offenders, f"detector false positive: {label} ({source!r})"
