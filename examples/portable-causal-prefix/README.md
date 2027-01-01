# AI causal-prefix check: portable 16 KB trial

[Download the small ZIP](causal-prefix-kit.zip), extract it into a new
folder, and in that folder run:

```sh
python -S -B try_causal_prefix.py
```

No package installation, model weights, API account or network call.
The included arrays were actually produced by two ONNX
ReferenceEvaluator versions from invented attention inputs. The
three controls distinguish a stable and suffix-sensitive causal
prefix (exit 0), an unintended changed prefix (1), and a constant
output where the experiment is inconclusive (2). The trial command
itself exits 0 if all three outcomes are correctly distinguished.

For your own independently captured per-token vectors, use the
included `causal_prefix_receipt.py` and its guide. This is limited
to the selected causal contract and test cases; it does not establish
production model behavior or reproduce the reported AIMv2 defect.

ZIP SHA-256:
`917d14957aadef604ad28c9cc575fb73e9fc04ff5e09b7ce700df7bd72964c3d`
(16,182 bytes). Source:
[DigitWitness fixed revision](https://github.com/aevumworks/digitwitness/tree/08fd83b449c35f0f2426299ed7318b921572bd9d).
[Original study and source verification](https://github.com/aevumworks/digitwitness/blob/08fd83b449c35f0f2426299ed7318b921572bd9d/CAUSAL-PREFIX-RECEIPT.md).
The small ZIP contains exactly five files copied verbatim from that
revision, including its license. It is separate from the existing 43
reviewed full-source archive registry.

Maintainers can reproduce the exact ZIP from the approved full
source ZIP via `python -S -B build.py digitwitness.zip new-kit.zip`.
The builder refuses an existing destination; no files are installed.
