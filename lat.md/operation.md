# Build from the intended content revision

[[scripts/prepare-content]] checks an explicit CONTENT_REPO_ROOT, then a sibling checkout, then the managed checkout.

Verify the selected path and revision. An existing checkout can contain working changes. Inspect both tracked and untracked inputs before a release.

The preparation step mirrors files into the generated posts directory with exclusions and deletion. It rejects a nested Git checkout at the destination. Keep editable sources outside that output directory. Inspect [[site-content-excludes.txt]] before diagnosing a missing page.

## Troubleshooting and verification

Preparation restores timestamps for unchanged tracked pages and preserves working changes for cache invalidation.

Follow [[scripts/build-site]] from preparation to rendering. Compare a changed page against a fresh build if the output appears stale.

A merge in content can trigger downstream work. Inspect the actual build result and the public page including its citation links. A successful repository event alone cannot establish what readers received.

See [[diagrams|the system views]] and [[lat|the component overview]].

[[tests/test_prepare_content.py#Preparation]] exercises the timestamp rules using a disposable checkout.
