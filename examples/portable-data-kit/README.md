# DigitWitness portable data kit — no install
Download the ZIP, extract it, and in its directory run:

```sh
python -S -B verify.py
python -I -S digitwitness-data-kit.pyz --help
```

Python 3.10+; no third-party packages, internet access, or account needed.
The ZIP contains a built 40 KB application plus the exact public MIT-licensed
source, deterministic builder, and recorded synthetic native captures from
[DigitWitness commit 5232166](https://github.com/aevumworks/digitwitness/tree/52321666def0a7cdb7e448e21281c77d4ee51763).
The verification checks SHA-256 and equality to a fresh build, then runs the
original 41-call demo. It checks time units, literal customer pairing,
hierarchical CSV cells, and fixed-width binary records. Eight omitted
binary-column receipts fail while 24 captured controls match.

Run the bundled application with your own approved data using the
[full command guide](https://github.com/aevumworks/digitwitness/blob/52321666def0a7cdb7e448e21281c77d4ee51763/DATA-KIT.md).
No files are uploaded. This evidence checks recorded JSON values, not
live native producers or direct Parquet files, and is not authentication
or a signed release.
