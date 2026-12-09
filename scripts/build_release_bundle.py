#!/usr/bin/env python3
"""Build the filtered, deterministic release ZIP and its manifest.

The bundle includes the skill (topics, references, workflows, templates),
documentation, scripts, the offline CLI, examples, governance files, and
workflow/template metadata. Tests, caches, credentials, build output, local
databases, and machine-local files are excluded.

Two manifests are produced:

1. ``release-manifest.json`` inside the ZIP. Because a ZIP cannot contain its
   own hash, this manifest records ``artifact_sha256`` as a digest of the
   payload (all bundled files except the manifest itself) and states that
   scope explicitly.
2. ``dist/release-manifest.json`` next to the ZIP. This sidecar records the
   SHA-256 of the final published ZIP and the payload digest.

``SHA256SUMS`` is written by the release workflow over the ZIP, SBOM, sidecar
manifest, and validation report.

Usage:
    python scripts/build_release_bundle.py --version 2.1.0
    python scripts/build_release_bundle.py --version 2.1.0 --output-dir dist
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

SEMVER = re.compile(r"^v?(\d+\.\d+\.\d+(?:-[0-9A-Za-z][0-9A-Za-z.-]*)?)$")
DEFAULT_REPO_URL = "https://github.com/ghanendrasahu/production-engineering"

INCLUDE_ROOTS = (
    ".agents/skills/production-engineering/",
    ".github/",
    "audit/",
    "docs/",
    "examples/",
    "pe_cli/",
    "scripts/",
)
INCLUDE_FILES = {
    ".editorconfig",
    ".gitattributes",
    ".gitignore",
    "CHANGELOG.md",
    "CITATION.cff",
    "CODEOWNERS",
    "CODE_OF_CONDUCT.md",
    "CONTRIBUTING.md",
    "LICENSE",
    "MAINTAINERS.md",
    "README.md",
    "ROADMAP.md",
    "SECURITY.md",
    "SUPPORT.md",
    "pyproject.toml",
}
EXCLUDE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
    "reports",
    "tests",
    "coverage",
}
EXCLUDE_SUFFIXES = {
    ".db",
    ".db-journal",
    ".sqlite",
    ".sqlite3",
    ".pyc",
    ".pyo",
    ".pem",
    ".key",
    ".p12",
    ".pfx",
}
EXCLUDE_NAMES = {
    ".coverage",
    ".env",
    "example.db",
}


@dataclass(frozen=True)
class BundledFile:
    path: str
    mode: str
    data: bytes

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.data).hexdigest()


def _git(*args: str, check: bool = True) -> str:
    return subprocess.run(
        ["git", *args],
        cwd=REPO,
        capture_output=True,
        text=True,
        timeout=60,
        check=check,
    ).stdout


def resolve_commit(ref: str) -> str:
    sha = _git("rev-parse", ref).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError(f"cannot resolve a full commit SHA for {ref!r}")
    return sha


def _tracked_files(ref: str) -> list[tuple[str, str, str]]:
    raw = subprocess.run(
        ["git", "ls-tree", "-r", "-z", ref],
        cwd=REPO,
        capture_output=True,
        timeout=60,
        check=True,
    ).stdout
    files: list[tuple[str, str, str]] = []
    for item in raw.split(b"\0"):
        if not item:
            continue
        metadata, path = item.split(b"\t", 1)
        mode, _kind, sha = metadata.decode().split()
        files.append((path.decode("utf-8"), mode, sha))
    return files


def _cat_blobs(shas: list[str]) -> dict[str, bytes]:
    """Fetch every blob in one ``git cat-file --batch`` process.

    Spawning one ``git show`` per bundled file is needlessly slow (hundreds
    of processes) and fragile on constrained machines; batch mode does the
    same work in a single invocation. Blobs are returned keyed by object SHA.
    """

    if not shas:
        return {}
    proc = subprocess.Popen(
        ["git", "cat-file", "--batch"],
        cwd=REPO,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    assert proc.stdin is not None and proc.stdout is not None
    blobs: dict[str, bytes] = {}
    try:
        for sha in shas:
            proc.stdin.write(f"{sha}\n".encode())
            proc.stdin.flush()
            header = proc.stdout.readline().decode().split()
            if len(header) < 3 or header[1] == "missing":
                raise ValueError(f"git cat-file cannot read object {sha}")
            _found_sha, _kind, size = header[0], header[1], int(header[2])
            data = b""
            while len(data) < size:
                chunk = proc.stdout.read(size - len(data))
                if not chunk:
                    raise ValueError(f"short read from git cat-file for {sha}")
                data += chunk
            proc.stdout.read(1)  # trailing LF after each blob
            blobs[sha] = data
    finally:
        try:
            proc.stdin.close()
        except BrokenPipeError:
            proc.stdin = None  # pipe already gone; nothing left to close
        proc.wait(timeout=60)
    return blobs


def is_included(path: str) -> bool:
    parts = Path(path).parts
    if any(part in EXCLUDE_DIRS for part in parts):
        return False
    name = parts[-1]
    if name in EXCLUDE_NAMES:
        return False
    if any(name.endswith(suffix) for suffix in EXCLUDE_SUFFIXES):
        return False
    if name.startswith("secrets."):
        return False
    if path.startswith(INCLUDE_ROOTS) or path in INCLUDE_FILES:
        return True
    return False


def collect_files(ref: str = "HEAD") -> list[BundledFile]:
    tracked = [
        (path, mode, sha)
        for path, mode, sha in _tracked_files(ref)
        if mode != "160000" and is_included(path)  # skip submodule gitlinks
    ]
    blobs = _cat_blobs([sha for _path, _mode, sha in tracked])
    selected = [
        BundledFile(path=path, mode=mode, data=blobs[sha])
        for path, mode, sha in tracked
    ]
    selected.sort(key=lambda item: item.path)
    if not selected:
        raise ValueError("no files selected for the release bundle")
    return selected


def payload_sha256(files: Iterable[BundledFile]) -> str:
    digest = hashlib.sha256()
    for item in files:
        digest.update(item.path.encode("utf-8"))
        digest.update(b"\0")
        digest.update(bytes.fromhex(item.sha256))
    return digest.hexdigest()


def _zip_timestamp(timestamp: str | None, commit: str) -> tuple[int, int, int, int, int, int]:
    if timestamp:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    else:
        epoch = int(_git("show", "-s", "--format=%ct", commit).strip())
        parsed = datetime.fromtimestamp(epoch, tz=timezone.utc)
    if parsed.year < 1980:
        parsed = parsed.replace(year=1980, month=1, day=1)
    return (
        parsed.year,
        parsed.month,
        parsed.day,
        parsed.hour,
        parsed.minute,
        parsed.second,
    )


def _topic_count() -> int:
    catalog = REPO / "docs" / "topic-catalog.json"
    data = json.loads(catalog.read_text(encoding="utf-8"))
    return len(data)


def build_manifest(
    *,
    version: str,
    commit: str,
    timestamp: str,
    repository_url: str,
    topic_count: int,
    payload_digest: str,
    artifact_sha256: str,
    artifact_sha256_scope: str,
    artifact_filename: str,
    validation_status: str,
) -> dict:
    return {
        "manifest_version": "1.0",
        "release_version": version,
        "source_commit_sha": commit,
        "build_timestamp": timestamp,
        "repository_url": repository_url,
        "topic_count": topic_count,
        "artifact_filename": artifact_filename,
        "artifact_sha256": artifact_sha256,
        "artifact_sha256_scope": artifact_sha256_scope,
        "bundle_payload_sha256": payload_digest,
        "validation_status": validation_status,
        "topic_id_range": "1-111",
        "bundle_contents": {
            "skill": ".agents/skills/production-engineering/",
            "docs": "docs/",
            "scripts": "scripts/",
            "cli": "pe_cli/",
            "examples": "examples/",
            "workflows_and_templates": ".github/",
        },
        "excluded": [
            "tests/",
            "caches and virtual environments",
            "dist/, build/, reports/",
            "credentials, .env, private keys, local databases",
        ],
    }


def build_bundle(
    *,
    version: str,
    output_dir: Path,
    ref: str = "HEAD",
    repository_url: str = DEFAULT_REPO_URL,
    timestamp: str | None = None,
    validation_status: str = "pass (see release-validation.json)",
    expected_topics: int = 111,
) -> dict:
    version = version.lstrip("v")
    if not SEMVER.match(version):
        raise ValueError(f"invalid version {version!r}")
    commit = resolve_commit(ref)
    files = collect_files(ref)
    topics = _topic_count()
    if topics != expected_topics:
        raise ValueError(f"catalog has {topics} topics; expected {expected_topics}")

    build_timestamp = timestamp or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload_digest = payload_sha256(files)
    artifact_name = f"production-engineering-v{version}.zip"
    prefix = f"production-engineering-v{version}/"

    in_zip_manifest = build_manifest(
        version=version,
        commit=commit,
        timestamp=build_timestamp,
        repository_url=repository_url,
        topic_count=topics,
        payload_digest=payload_digest,
        artifact_sha256=payload_digest,
        artifact_sha256_scope=(
            "sha256 over sorted (path NUL sha256(content)) entries, "
            "excluding release-manifest.json"
        ),
        artifact_filename=artifact_name,
        validation_status=validation_status,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    zip_path = output_dir / artifact_name
    date_time = _zip_timestamp(timestamp, commit)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for item in files:
            info = zipfile.ZipInfo(prefix + item.path, date_time=date_time)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if item.mode == "100755" else 0o644) << 16
            archive.writestr(info, item.data)
        manifest_bytes = (
            json.dumps(in_zip_manifest, indent=2, ensure_ascii=False) + "\n"
        ).encode("utf-8")
        info = zipfile.ZipInfo(prefix + "release-manifest.json", date_time=date_time)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        archive.writestr(info, manifest_bytes)

    final_digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    sidecar = build_manifest(
        version=version,
        commit=commit,
        timestamp=build_timestamp,
        repository_url=repository_url,
        topic_count=topics,
        payload_digest=payload_digest,
        artifact_sha256=final_digest,
        artifact_sha256_scope="sha256 of the published ZIP file",
        artifact_filename=artifact_name,
        validation_status=validation_status,
    )
    sidecar_path = output_dir / "release-manifest.json"
    sidecar_path.write_text(
        json.dumps(sidecar, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return {
        "version": version,
        "commit": commit,
        "artifact": str(zip_path),
        "artifact_sha256": final_digest,
        "manifest": str(sidecar_path),
        "bundle_payload_sha256": payload_digest,
        "file_count": len(files) + 1,
        "topic_count": topics,
    }


def _version_from_skill() -> str:
    text = (REPO / ".agents/skills/production-engineering/SKILL.md").read_text(
        encoding="utf-8"
    )
    match = re.search(r"\*\*Version:\*\*\s+(\d+\.\d+\.\d+)", text)
    if not match:
        raise ValueError("SKILL.md has no version")
    return match.group(1)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", help="release version (default: SKILL.md)")
    parser.add_argument("--output-dir", type=Path, default=REPO / "dist")
    parser.add_argument("--ref", default="HEAD", help="git ref to bundle (default HEAD)")
    parser.add_argument(
        "--repository-url",
        default=os.environ.get("RELEASE_REPOSITORY_URL", DEFAULT_REPO_URL),
    )
    parser.add_argument("--timestamp", help="ISO-8601 build timestamp")
    parser.add_argument(
        "--validation-status",
        default="pass (see release-validation.json)",
    )
    parser.add_argument("--expected-topics", type=int, default=111)
    args = parser.parse_args(argv)

    try:
        version = (args.version or _version_from_skill()).lstrip("v")
        result = build_bundle(
            version=version,
            output_dir=args.output_dir,
            ref=args.ref,
            repository_url=args.repository_url,
            timestamp=args.timestamp,
            validation_status=args.validation_status,
            expected_topics=args.expected_topics,
        )
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
