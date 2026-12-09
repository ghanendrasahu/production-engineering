# Releasing Production Engineering Skills

This document is the release runbook for maintainers. It covers the versioning
policy, the tag-and-publish flow, the pre-release checklist, artifact
verification, and rollback.

The authoritative artifact is the **Git tag**. A version is released only when
`.github/workflows/release.yml` succeeds for a `v*` tag and the GitHub Release
is published. Files in the tree (CHANGELOG, CITATION, SKILL.md, README,
`pyproject.toml`) must agree with the tag; `tests/test_release_metadata.py` and
`scripts/validate_release.py` enforce that agreement.

Since v2.1.0 the published bundle is **filtered and manifested**, not a raw
`git archive`. The workflow builds the ZIP with
`scripts/build_release_bundle.py`, validates the tagged tree with
`scripts/validate_release.py`, and writes release notes from `CHANGELOG.md`
with `scripts/release_notes.py`.

## Versioning Policy

The project follows [Semantic Versioning 2.0.0](https://semver.org/). The
"public API" of this repository is the skill contract, not a runtime library:

| Surface | Examples |
|---|---|
| Skill contract | Skill ID, activation rules, decision framework, safety rules |
| Topic identity | Topic IDs (1–111), slugs, file paths, required 24-section shape |
| Machine-readable catalog | `docs/topic-catalog.json` field names and semantics |
| Tooling CLI | `scripts/*.py` flags, exit codes, JSON report schemas |
| Agent support | Documented install/discovery paths per agent |

### What each bump means

| Bump | Use for | Examples |
|---|---|---|
| **MAJOR** | A change that breaks an existing consumer | Renaming the skill, renumbering/removing topics, breaking the catalog schema, removing CLI flags or report fields, dropping a documented agent path |
| **MINOR** | Backward-compatible additions | New topics (112+), references, workflows, templates, examples, catalog fields, scripts, CI gates |
| **PATCH** | Fixes with no new surface | Factual corrections, broken links, typos, dependency and action pin updates, packaging fixes, small CI fixes |

Security fixes ship as the smallest release that carries them (usually PATCH).
If a fix must stay private until users can upgrade, prepare it in a private
GitHub Security Advisory and release immediately after the advisory is ready.

Topic IDs are permanent. Adding topic 112 is a MINOR release; renaming or
renumbering topic 1 is a MAJOR release.

### Release history

| Version | Date | Notes |
|---|---|---|
| 2.1.0 | 2026-12-09 | Offline CLI, release validator/manifest, Node port, community docs |
| 2.0.0 | 2026-12-09 | Catalog, agent suite, link checks, supply chain, CI hardening |
| 1.2.0 | 2026-11-09 | Governance, live Docker CI, review matrix |
| 1.1.0 | — | Changes merged but never tagged; consolidated into 1.2.0 |
| 1.0.1 | 2026-11-08 | Security hardening |
| 1.0.0 | 2026-11-08 | First public release |

The missing `v1.1.0` tag is intentional and documented in
[CHANGELOG.md](../CHANGELOG.md); do not create it retroactively.

## Release Flow

The project uses trunk-based development. Releases are cut from `main`; there
are no long-lived release branches, and tags are never moved after publication.

```
feature branch ──PR──▶ main ──tag vX.Y.Z──▶ release.yml ──▶ GitHub Release
```

1. **Freeze the version.** Choose the bump from the policy above.
2. **Open the release PR.** Update every version-bearing file and finalize the
   changelog (see checklist below).
3. **Pass CI and review.** All required checks must be green, including the
   Python 3.11/3.12 matrix, example validation, Node tests/image build, and the
   RabbitMQ and Postgres integration jobs.
4. **Merge to `main`.** Squash merge; the tag will point at the merge commit.
5. **Tag the merge commit.** Use an annotated tag and push it.
6. **Watch the release workflow.** It validates the tagged tree, runs the test
   suite, builds the filtered ZIP bundle and sidecar manifest, generates the
   validation report and SPDX SBOM, writes changelog-driven notes, checksums
   every published asset, attests provenance, and publishes the GitHub Release.
7. **Verify the published artifacts** from a clean directory (see
   [Verifying a Release](#verifying-a-release)).
8. **Announce** in GitHub Discussions; link the release notes.

```bash
git switch main
git pull --ff-only
git tag -a v2.1.0 -m "v2.1.0"
git push origin v2.1.0
```

Do not create a `v*` tag to test the workflow: a successful run publishes a
real release. Test workflow changes on a fork or with a scratch tag in a fork.
Tags containing a hyphen (`v2.1.0-rc.1`) are published as **prereleases**, which
are excluded from the "latest release" badge.

If the repository uses branch protection, the release PR needs the configured
approval; maintainers must not bypass it. The person who tags the merge commit
should confirm the merged commit is the commit they reviewed.

### Pre-release checklist

Copy this into the release PR description and tick every item.

- [ ] Version chosen per the SemVer policy; not a rebuild of a published tag
- [ ] `CHANGELOG.md` has a dated `## [X.Y.Z] — YYYY-MM-DD` section; links and
      claims match what actually shipped
- [ ] `CITATION.cff` `version` and `date-released` match the release
- [ ] `SKILL.md` `**Version:**` matches the release
- [ ] `README.md` release status, upgrade tag, roadmap, and current-release
      text match the release
- [ ] `pyproject.toml` package version matches the release
- [ ] `SECURITY.md` supported-versions table is still accurate
- [ ] Catalog and index regenerated and drift checks pass
- [ ] `scripts/validate_release.py` passes with zero blocking findings; warnings
      are recorded in the audit file, not hidden
- [ ] `docs/agent-test-results.md` was regenerated at the release commit and
      still says the suite is offline, not a live agent runtime proof
- [ ] Full validation and test suite pass locally
- [ ] Release bundle builds locally and its manifest matches the ZIP
- [ ] CI green on the release PR (all required checks)
- [ ] Release PR reviewed and squash-merged to `main`
- [ ] Annotated tag created on the merge commit and pushed
- [ ] Release workflow succeeded and assets verified (below)
- [ ] Release notes reviewed; Discussion announcement posted

### Local gate before tagging

```bash
python scripts/check_topic_coverage.py
python scripts/validate_skills.py
python scripts/generate_topic_index.py --check
python scripts/generate_topic_catalog.py --check
python scripts/validate_release.py \
  --output reports/release-validation.json \
  --markdown reports/release-validation.md
python scripts/agent_compatibility_check.py --check
python scripts/check_external_links.py --offline
node --test examples/node-service/test/server.test.js
python -m pytest tests/ -q
```

CI runs the same checks plus live RabbitMQ and Postgres integration jobs and the
Node image build. Docker-based jobs are verified on GitHub-hosted CI, not
necessarily on a maintainer's laptop. A release is not tagged from a branch
with failing or skipped required checks.

## Release Artifacts

`release.yml` runs on every `v*` tag push and publishes:

| Asset | Producer | Purpose |
|---|---|---|
| `production-engineering-vX.Y.Z.zip` | `scripts/build_release_bundle.py` | Filtered, deterministic source bundle with an in-ZIP manifest |
| `release-manifest.json` | `scripts/build_release_bundle.py` | Source commit, build timestamp, topic count, validation status, payload digest, and final ZIP SHA-256 |
| `release-validation.json` | `scripts/validate_release.py` | Machine-readable release-gate report (blocking vs warning) |
| `release-validation.md` | `scripts/validate_release.py` | Human-readable copy of the same report; uploaded as a workflow artifact |
| `sbom.spdx.json` | `anchore/sbom-action` | SPDX software bill of materials |
| `RELEASE_NOTES.md` | `scripts/release_notes.py` | Changelog section, artifact list, verification and upgrade steps, known limitations |
| `SHA256SUMS` | `sha256sum` | Integrity for every published asset |
| GitHub-generated source archives | GitHub | Automatic tarball/zip of the tag |
| Build-provenance attestation | `actions/attest-build-provenance` | Proves which workflow and tag built the assets |

The bundle intentionally excludes `tests/`, caches, virtual environments,
`dist/`, `build/`, `reports/`, credentials, `.env` files, private keys, and
local databases. The in-ZIP `release-manifest.json` cannot contain its own
archive hash, so it records `artifact_sha256` as the digest of the payload
(explicitly scoped in `artifact_sha256_scope`); the sidecar
`release-manifest.json` published next to the ZIP records the final ZIP hash.

The workflow only runs for SemVer tags whose commit is an ancestor of `main`.
It declares `contents: write`, `id-token: write`, and `attestations: write`; no
other workflow receives those permissions. The validation step runs before the
bundle is built, and the release is not published if the gate fails.

## Verifying a Release (Verification)

Run this from a clean directory. Replace `2.1.0` with the release version:

```bash
mkdir -p /tmp/verify-v2.1.0 && cd /tmp/verify-v2.1.0
gh release download v2.1.0 \
  --repo ghanendrasahu/production-engineering \
  --dir .
sha256sum -c SHA256SUMS

gh attestation verify production-engineering-v2.1.0.zip \
  --repo ghanendrasahu/production-engineering

python - <<'PY'
import hashlib, json
manifest = json.load(open("release-manifest.json"))
digest = hashlib.sha256(
    open("production-engineering-v2.1.0.zip", "rb").read()
).hexdigest()
assert manifest["artifact_sha256"] == digest, "manifest digest mismatch"
assert manifest["release_version"] == "2.1.0"
assert manifest["topic_count"] == 111
print("manifest digest matches ZIP:", digest)
PY

jq '.packages | length' sbom.spdx.json
unzip -l production-engineering-v2.1.0.zip | head
python scripts/validate_release.py --manifest release-manifest.json  # inside the extracted bundle
```

Expected: every checksum is `OK`; attestation verification reports the tag and
workflow as the signer; the SBOM lists packages; the ZIP contains the filtered
bundle under `production-engineering-v2.1.0/` (no `tests/`, no caches, no
`.env`/keys/local DBs) plus `release-manifest.json` inside the archive; the
sidecar manifest in the release assets records the final ZIP SHA-256.

Verification proves integrity and provenance of the published artifact. It
does not by itself prove that every topic claim was independently reviewed —
see [`docs/source-verification.md`](source-verification.md).

If attestations are unavailable (for example, a private mirror without the
required plan), rely on `SHA256SUMS` and the recorded workflow run, and say so
when reporting the result. Absence of an attestation is a limitation, not a
pass.

## Rollback and Hotfixes

Tags that have a published release are **immutable**.

- **Workflow failed before publication:** delete the tag, fix the problem on
  `main`, and tag again.
  ```bash
  git push origin :refs/tags/vX.Y.Z
  git tag -d vX.Y.Z
  ```
- **Release published but broken:** do not move or delete the tag. Fix forward
  on `main` and publish a PATCH release.
- **Release published by mistake (empty or wrong assets):** delete the GitHub
  Release and the tag only if no downstream consumer could have used it; record
  the action in the release notes. When in doubt, fix forward.
- **Security fix for an older line:** branch from the affected tag, apply the
  fix, review, and publish a PATCH release. Only the latest minor receives
  regular fixes; older lines get security fixes on a best-effort basis, as
  stated in [SECURITY.md](../SECURITY.md).

Never force-push `main` and never rewrite a published tag.

## Repository Settings

Recommended protections (configure once in GitHub settings):

- Protect `main`: required checks, one approving review, no force pushes, no
  deletions. The required check names are maintained in
  [README.md](../README.md#ci-and-maintenance).
- Add a tag ruleset for `v*` that restricts creation and deletion to
  maintainers. This prevents accidental tags from forks or automation.
- Keep private vulnerability reporting, secret scanning, and push protection
  enabled.

## Cadence

There is no fixed release schedule. Cut a release when `main` contains a
coherent, user-visible change set that is worth pinning. Documentation-only
corrections can batch into the next MINOR or PATCH; security fixes release as
soon as they are ready.
