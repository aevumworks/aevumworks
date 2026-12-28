# A complete Python dependency target receipt

A single successful `pip --target --upgrade` can leave another
distribution's metadata intact while removing its shared namespace
payload. This cross-repository consumer runs the actual PackReceipt
development CLI against a full preapproved wheel set, instead of
assuming that the upgraded package or metadata listing proves delivery.

[Hosted workflow](../../.github/workflows/pip-target-delivery.yml) uses
two disposable installation directories, actual pinned pip 26.3,
public google-auth 2.63.7 and google-genai 3.12.0. Each input wheel and
the entire PackReceipt source archive is independently SHA-256 pinned.
Only the local pip installer is run; no installed Google code is
imported, no live SDK call, credentials or paid API.

Local independent results and [hosted Linux + Windows run](https://github.com/aevumworks/aevumworks/actions/runs/52338865756):

| Stage | pip exit | Complete wheelhouse | Metadata roster | Target receipt |
| --- | ---: | --- | --- | --- |
| Install both into new target | 0 | match | match | match |
| Reinstall only auth with --upgrade | 0 | match | match | differs (731 GenAI files missing) |
| Rebuild both into a different target | 0 | match | match | match |

Use the [fixed PackReceipt source ZIP](https://github.com/aevumworks/packreceipt/archive/b7ef20ad61682213e9c4eba91a31e765646c844a.zip)
and the following commands in a disposable Python test environment,
from this checkout. The check script verifies the archive and both
wheel SHA-256 pins **before** extracting or installing the approved
artifacts in temporary directories.

```sh
python -m pip install pip==26.3
python -m pip download --no-deps --only-binary=:all: --dest wheelhouse google-auth==2.63.7 google-genai==3.12.0
python -B examples/pip-target-delivery/check.py packreceipt.zip wheelhouse
```

The actual [recorded local output](observed.json) is also asserted by
the hosted workflow. This is a read-only receiver acceptance example:
the check does not repair a real environment, prove dependency
compatibility, detect arbitrary extra payload, or certify runtime
imports. For ordinary purelib packages use a fresh target, retain the
full independently approved set, and verify all packages before
selecting it. No independent third-party adoption is claimed.

The checked-in approval JSON uses a Git LF checkout rule. The first hosted
Windows run refused the approval pin before installation. Local
checkout simulation with CRLF reproduces the difference; the LF rule
keeps the exact approved bytes rather than normalizing mismatches. Both hosted platforms subsequently passed all three cases.
