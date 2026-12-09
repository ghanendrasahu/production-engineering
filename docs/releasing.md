# Releasing Production Engineering Skills

This document is the release runbook for maintainers. It covers the versioning
policy, the tag-and-publish flow, the pre-release checklist, artifact
verification, and rollback.

The authoritative artifact is the **Git tag**. A version is released only when
`.github/workflows/release.yml` succeeds for a `v*` tag and the GitHub Release
is published. Files in the tree (CHANGELOG, CITATION, SKILL.md, README) must
agree with the tag; `tests/test_release_metadata.py` enforces that agreement.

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
   Python 3.11/3.12 matrix, examples, and the RabbitMQ integration job.
4. **Merge to `main`.** Squash merge; the tag will point at the merge commit.
5. **Tag the merge commit.** Use an annotated tag and push it.
6. **Watch the release workflow.** It validates the tagged tree, runs the test
   suite, builds the ZIP bundle and SPDX SBOM, writes checksums, attests
   provenance, and publishes the GitHub Release.
7. **Verify the published artifacts** from a clean directory.
8. **Announce** in GitHub Discussions; link the release notes.

```bash
git switch main
git pull --ff-only
git tag -a v2.0.0 -m "v2.0.0"
git push origin v2.0.0
```

Do not create a `v*` tag to test the workflow: a successful run publishes a
real release. Test workflow changes on a fork or with a scratch tag in a fork.
Tags containing a hyphen (`v2.1.0-rc.1`) are published as **prereleases**, which
are excluded from the "latest release" badge.

### Pre-release checklist

Copy this into the release PR description and tick every item.

- [ ] Version chosen per the SemVer policy; not a rebuild of a published tag
- [ ] `CHANGELOG.md` has a dated `## [X.Y.Z] — YYYY-MM-DD` section; links and
      claims match what actually shipped
- [ ] `CITATION.cff` `version` and `date-released` match the release
- [ ] `SKILL.md` `**Version:**` matches the release
- [ ] `README.md` release status, upgrade tag, roadmap, and current-release
      text match the release
- [ ] `SECURITY.md` supported-versions table is still accurate
- [ ] Catalog and index regenerated and drift checks pass
- [ ] Full validation and test suite pass locally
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
python scripts/agent_compatibility_check.py --check
python scripts/check_external_links.py --offline
python -m pytest tests/ -q
```

CI runs the same checks plus the example and RabbitMQ jobs. A release is not
tagged from a branch with failing or skipped required checks.

## Release Artifacts

`release.yml` runs on every `v*` tag push and publishes:

| Asset | Producer | Purpose |
|---|---|---|
| `production-engineering-vX.Y.Z.zip` | `git archive` of the tagged tree | Reproducible source bundle |
| `sbom.spdx.json` | `anchore/sbom-action` | SPDX software bill of materials |
| `SHA256SUMS` | `sha256sum` | Integrity for the ZIP and SBOM |
| GitHub-generated source archives | GitHub | Automatic tarball/zip of the tag |
| Build-provenance attestation | `actions/attest-build-provenance` | Proves which workflow built the assets |

The workflow only runs for SemVer tags whose commit is an ancestor of `main`.
It declares `contents: write`, `id-token: write`, and `attestations: write`; no
other workflow receives those permissions.

## Verifying a Release

Run this from a clean directory:

```bash
mkdir -p /tmp/verify-v2.0.0 && cd /tmp/verify-v2.0.0
gh release download v2.0.0 \
  --repo ghanendrasahu/production-engineering \
  --dir .
sha256sum -c SHA256SUMS

gh attestation verify production-engineering-v2.0.0.zip \
  --repo ghanendrasahu/production-engineering

jq '.packages | length' sbom.spdx.json
unzip -l production-engineering-v2.0.0.zip | head
```

Expected: every checksum is `OK`; attestation verification reports the tag and
workflow as the signer; the SBOM lists packages; the ZIP contains the tagged
tree under `production-engineering-v2.0.0/`.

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
