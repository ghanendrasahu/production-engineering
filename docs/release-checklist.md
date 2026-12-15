# Release Checklist

Copy into the release PR description and tick every item. Full policy and
rollback procedure: [`docs/releasing.md`](releasing.md).

## Prepare

- [ ] Version chosen per Semantic Versioning; v2.0.0 left immutable.
- [ ] `SKILL.md`, `CITATION.cff`, `CHANGELOG.md`, `README.md`, `pyproject.toml`
      all carry the new version; CITATION date matches CHANGELOG date.
- [ ] `docs/releasing.md` release-history row added.
- [ ] Catalog/index regenerated; drift checks pass.
- [ ] `audit/vX.Y.Z-audit.md` written with implemented vs unverified scope.
- [ ] `docs/agent-test-results.md` regenerated at the release commit. Pass
      `--runtime-tested <agent>` for every agent whose live session is being
      claimed in that release, so the report's tier matches the claim. Agents
      without a recorded session stay `partial`/`manual`.
- [ ] Dependabot PRs incorporated or explicitly excepted in the audit.

## Validate locally

```bash
python scripts/check_topic_coverage.py
python scripts/validate_skills.py
python scripts/generate_topic_index.py --check
python scripts/generate_topic_catalog.py --check
python scripts/validate_release.py \
  --output reports/release-validation.json \
  --markdown reports/release-validation.md
node --test examples/node-service/test/server.test.js
python -m pytest tests/ -q
python scripts/build_release_bundle.py --version X.Y.Z --output-dir dist
```

- [ ] Zero blocking findings; warnings recorded in the audit, not hidden.
- [ ] Built ZIP's sidecar manifest SHA-256 matches the ZIP; bundle contains
      no `tests/`, caches, credentials, or local DBs.

## Review, merge, tag

- [ ] Release PR CI green (Python matrix, examples, Node, RabbitMQ, Postgres).
- [ ] Required approval obtained — branch protection is not bypassed.
- [ ] Squash-merged to `main`.
- [ ] Annotated tag `vX.Y.Z` created on the merge commit and pushed.

## Publish and verify

- [ ] `release.yml` run succeeds: validator, tests, filtered bundle+manifest,
      SBOM, changelog notes, `SHA256SUMS`, attestation, release publication.
- [ ] Assets downloaded to a clean directory; `sha256sum -c SHA256SUMS` passes.
- [ ] Manifest digest matches ZIP; `gh attestation verify` passes (or the
      limitation is recorded).
- [ ] Release notes reviewed; Discussion announcement posted; audit updated
      with the release record (tag, run URL, asset hashes).
