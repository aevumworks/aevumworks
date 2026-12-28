# A hosted artifact with correct bytes can still fail execution

This same-owner Ubuntu workflow compares the official GitHub Actions
[upload v7.0.2](https://github.com/actions/upload-artifact/blob/cf430e030ddbb5b0abf93d22962f4752f3646cd9/action.yml)
and [download v8.0.2](https://github.com/actions/download-artifact/blob/9000827ccba6bdab643e8b6fd33ac0654aef8333/README.md#maintaining-file-permissions)
paths. These docs explain the permission-loss boundary and tar remedy.
The [workflow](../../.github/workflows/packreceipt-mode-action-demo.yml)
is a hosted test, not a claim of third-party adoption. [Actual hosted run](https://github.com/aevumworks/aevumworks/actions/runs/52318790830) passed all steps on Ubuntu.

Two preapproved fictional files have exact independent byte hashes and
POSIX modes (launcher 0755, data 0644). The transport recipes are:

1. Standard folder artifact. Observed: exact bytes pass, launcher mode
   fails (0644 instead of 0755).
2. Deterministic single tar uploaded with `archive: false`. Download the
   raw file; check its independently approved complete SHA-256, exact
   regular member roster and modes **before** extracting. Observed:
   byte and mode gates pass, known fixture launcher executes.

| Actual hosted recipient | PackReceipt bytes | Launcher | Data | Mode gate |
| --- | --- | --- | --- | --- |
| Standard folder artifact | match | 0644 | 0644 | differs |
| Raw pinned tar | match | 0755 | 0644 | match |

The known fixture launcher executed successfully after the raw tar
passed both gates. This is actual artifact upload/download evidence,
not merely local ZIP/TAR simulation. The negative control succeeds as
a test while showing why a release must also require the mode gate.

The [byte manifest](approved.json) and separate
[mode/transport contract](mode-contract.json) are committed before CI
and not derived from received files. The receiver uses the pinned
PackReceipt composite action for bytes; the independent mode check
uses actual filesystem mode bits. Blanket chmod cannot distinguish
the launcher's expected permissions from data-file permissions.

This recipe is for a specific, already trusted tar, not an extractor
for arbitrary uploads. Do not execute unapproved files. The synthetic
fixture is harmless, contains no private data, and only temporary
artifacts are uploaded with one-day retention.
