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


def _direct_string_display_elements(tree):
    """Yield (start_line, end_line) for direct string-literal elements of
    list/set/tuple displays.

    CodeQL's ``py/implicit-string-concatenation-in-list`` fires when such an
    element is formed by implicitly concatenating two or more string
    literals. CPython folds ``"a" "b"`` into one ``ast.Constant``, so the AST
    alone cannot see the split; the token stream can.
    """
    import ast

    class Visitor(ast.NodeVisitor):
        def __init__(self):
            self.elements = []

        def _record(self, node):
            for element in getattr(node, "elts", []):
                if isinstance(element, ast.Constant) and isinstance(element.value, str):
                    self.elements.append((element.lineno, element.end_lineno))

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


def test_no_implicit_string_concatenation_in_list_literals():
    """Guard the CodeQL rule py/implicit-string-concatenation-in-list.

    A string literal that is one element of a list/set/tuple display and is
    built by implicit concatenation is almost always a missing comma. Use an
    explicit ``+`` instead.
    """
    import ast
    import io
    import tokenize

    offenders: list[str] = []
    for path in sorted(REPO.rglob("*.py")):
        rel = path.relative_to(REPO)
        if any(
            part in {".git", ".venv", "__pycache__", "node_modules"}
            for part in rel.parts
        ):
            continue
        source = path.read_text(encoding="utf-8")
        try:
            tree = ast.parse(source)
            tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
        except (SyntaxError, tokenize.TokenError):  # pragma: no cover
            continue
        strings = [t for t in tokens if t.type == tokenize.STRING]
        if not strings:
            continue
        for start_line, end_line in _direct_string_display_elements(tree):
            inside = [
                t for t in strings if t.start[0] >= start_line and t.end[0] <= end_line
            ]
            for i in range(len(inside) - 1):
                first, second = inside[i], inside[i + 1]
                between = [
                    t
                    for t in tokens
                    if t.start[0] >= first.start[0]
                    and t.end[0] <= second.end[0]
                    and t.type
                    not in (
                        tokenize.STRING,
                        tokenize.NL,
                        tokenize.COMMENT,
                        tokenize.INDENT,
                        tokenize.DEDENT,
                        tokenize.ENCODING,
                    )
                ]
                if not between:
                    offenders.append(
                        f"{rel}:{first.start[0]}-{second.end[0]} "
                        f"{(first.string + second.string)[:60]!r}"
                    )
                    break
    assert not offenders, "implicit string concatenation in a list element:\n" + (
        "\n".join(offenders)
    )
