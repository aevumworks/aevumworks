# A minimal cross-repository PackReceipt consumer

This is an **actual consumer workflow** in a separate Aevum repository,
not external adoption or a Marketplace release. The action is pinned to
the reviewed development SHA, no PackReceipt package installation needed.

- [Workflow](../../.github/workflows/packreceipt-action-demo.yml)
- [Independently approved manifest](approved.json) with fixed
  SHA-256 `6fef030cabc3e42f80aaf08542f0af4de88d2f314317554b57e90cc2743662a8`.

For your own workflow, create your approval separately from the artifact
being checked and retain the approved digest independently. Then:

```yaml
- uses: aevumworks/packreceipt@95c8897171a5acb6fd7b579123445d597aa9a280
  id: verify
  with:
    manifest: approval/manifest.json
    manifest-sha256: YOUR_INDEPENDENTLY_APPROVED_SHA256
    folder: received/payload
    html: reports/verify.html
    json: reports/verify.json
```

Provide Python 3.10+, ordinary workspace paths, existing report directory,
trusted quiet files, and new report paths outside the candidate folder.
Exit 0 means matches, 1 differs, 2 unavailable. By default a nonzero
verdict fails the job; do not hide failure in a real release gate.
No package install, token, external transfer or hidden input inference.
The consumer fixture has a hidden required file: the exact recipient passes,
while a missing hidden member must fail even though the other file is
unchanged. The approval manifest is committed before workflow execution,
not generated from the candidate.
