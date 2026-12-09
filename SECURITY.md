# Security Policy

## Supported Versions

| Version | Supported | Notes |
| ------- | --------- | ----- |
| 2.x (current) | ✅ Security fixes | Current documentation and validation tooling |
| 1.x | ⚠️ Best effort | Security-relevant fixes only; no new content |
| < 1.0 | ❌ | Historical snapshots; upgrade to 2.x |

Version support covers the skill content, validation scripts, CI workflows, and
examples in this repository. It does **not** cover third-party tools or services
named in the documentation — report those upstream.

## Reporting a Vulnerability

Production Engineering Skills is a documentation and skill library and contains
no runtime service of its own. Vulnerabilities can still exist in:

- Code examples that invite insecure usage (for example, missing auth or unsafe defaults)
- Automation in `scripts/` and `.github/workflows/`
- Dependencies used by optional examples
- Supply-chain configuration (workflows, release artifacts)

**Do not open a public issue that includes exploitable detail.**

Instead:

1. Open a **private** report via [GitHub private vulnerability reporting](https://github.com/ghanendrasahu/production-engineering/security/advisories/new), or
2. Start a private [GitHub Discussion](https://github.com/ghanendrasahu/production-engineering/discussions) asking the maintainer to open a private channel.

Please include:

- A description of the issue and where it lives (file and line if possible)
- Steps to reproduce or a minimal example
- Your assessment of impact and severity
- Any suggested remediation

## Response Targets

- Acknowledgement: within 7 days
- Triage and severity assessment: within 14 days
- Fix or mitigation: as soon as reasonably possible, with credit to the reporter if desired

## Scope

### In scope

- Insecure or misleading guidance in topic documents, references, workflows, or templates
- Broken or dangerous automation or workflows
- Dependency vulnerabilities reachable through optional examples
- Release-integrity issues (checksums, SBOM, provenance)
- Credential-like content committed to the repository

### Out of scope

- General quality or style issues (open a normal PR or issue)
- Vulnerabilities in third-party tools named in documentation (report upstream)
- Findings that require modifying a user's machine, CI account, or repository settings

## Supply-Chain Controls

| Control | Implementation | Honest limitation |
|---|---|---|
| Static analysis | `.github/workflows/codeql.yml` (Python) | CodeQL requires code scanning to be available. On public GitHub it is; a private mirror without GitHub Advanced Security cannot run this workflow. |
| Dependency review | `.github/workflows/dependency-review.yml` on PRs | Requires the dependency graph. Public repositories have it by default; a mirror may not. |
| SBOM | `.github/workflows/sbom.yml` and `release.yml` generate SPDX JSON | SBOM covers the repository and example requirements, not transitive runtime state of a deployed system. |
| Release provenance | `actions/attest-build-provenance` in `release.yml` | Attestations are available on public repositories (or with supported plans); private mirrors may not be able to produce them. |
| Checksums | `SHA256SUMS` attached to each release | Checksums detect corruption; they do not prove authorship by themselves — use the attestation for that. |
| Container scanning | `.github/workflows/container-scan.yml` (Trivy, HIGH/CRITICAL) | Scans the example image only; base-image findings are informational and do not block merges in the first release cycle. |
| Image pinning | Example images use `tag@sha256:…` | Digest pinning improves reproducibility but does not make an image vulnerability-free. |
| Least privilege | Each workflow declares only the permissions it needs | Required checks are intentionally small; some security workflows are advisory and not required. |
| External links | `.github/workflows/external-link-check.yml` (warn-only) | Checks reachability of section-24 links only. A 200 response is **not** independent fact-checking, and network failures never block merges. |
| Dependency approval | [`docs/dependency-policy.md`](docs/dependency-policy.md) | Policy is enforced by review and CI checks, not a fully automated gate. |

## What This Repository Does Not Claim

- Not every external source has been independently reviewed or fact-checked.
- A passing CI run proves structure, tests, and configuration — not that every
  sentence in 111 topics is correct for your workload.
- The examples are teaching artifacts, not certified production deployments.
- Agent output produced with this skill is a draft, not doctrine.

## Safe Harbor

Good-faith research conducted in line with this policy will not be treated as a
violation of our terms. Do not access data that is not yours, including any data
in public demo instances. Do not run destructive tests against systems you do
not own or have permission to test.

Thank you for helping keep this project and its users safe.
