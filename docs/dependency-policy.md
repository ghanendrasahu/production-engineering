# Dependency Approval Policy

This repository ships Markdown knowledge and small, optional examples. It has
**no runtime service** and the core skill requires **no third-party package**.
This policy covers the code that does exist: CI workflows, validation scripts,
and example applications.

## Core principle

A dependency is approved only when it is **necessary, pinned, and replaceable**.
Prefer the standard library and the platform. Do not add a dependency to make a
validation script shorter or an example look more production-like.

## Rules by surface

| Surface | Requirement | Enforcement |
|---|---|---|
| GitHub Actions | Full commit SHA pin, version comment on the same line | Review; `tests/test_security.py` checks for least-privilege workflow permissions |
| Python examples | Version range with an upper bound in `requirements.txt`; installed only in CI example jobs | `pip` install; Dependabot weekly |
| Python validation scripts | Standard library only | `python -m py_compile` and import checks in CI |
| Container images | Tag **and** digest pin (`image:tag@sha256:…`) | Dependabot docker ecosystem; reviewed digest updates |
| Release artifacts | SBOM (SPDX JSON) + SHA-256 checksums + build provenance attestation | `release.yml` |
| New workflow/action | Justify need in the PR; pin to a full SHA; declare least-privilege `permissions` | Review + dependency review workflow |

## Approval workflow

1. **Dependabot PR** — CI must pass. Patch/minor updates may be merged after a
   green run and a skim of the release notes.
2. **Major version update or new dependency** — requires explicit maintainer
   review of the changelog, license, and maintenance status, plus a note in the
   PR describing why the dependency is needed.
3. **Container digest update** — review the upstream image tags and confirm the
   example still passes the integration job before merging.
4. **Action SHA update** — confirm the SHA belongs to the tagged release and the
   action still declares the permissions the workflow expects.
5. **Security advisory** — a high/critical advisory may bypass the normal
   cadence; document the exception in the PR.

## What is not approved

- Actions referenced by a mutable tag (`@v4`) or branch.
- Unbounded Python requirements (`package` without an upper bound) in examples.
- New dependencies in `scripts/` (core validation must stay stdlib-only).
- Container images with `latest` or an unpinned tag.
- Vendored binaries, copied code without a license, or packages with unknown
  provenance.

## Exceptions

Security fixes and accessibility of critical tooling may require a temporary
exception. Record it in the PR and open a follow-up issue to restore the rule.
An exception without a follow-up issue is not approved.

## Verification

```bash
# Action pins: every "uses:" line should include a 40-character SHA.
grep -R "uses: .*@v" .github/workflows/ || true

# Python example ranges have upper bounds.
grep -R ">=" examples/*/requirements.txt

# Images are digest-pinned.
grep -R "image:.*@sha256:" examples/*/docker-compose.yml
```

These are review aids, not a substitute for the approval workflow above.
