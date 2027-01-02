# Two compact local research trials · 两个免安装实证包

Download one exact ZIP and [the compact runner](verify_compact_trial.py).
No package installation, SDK, model, account or GPU to run either trial.
The runner checks the selected archive's size and SHA256 **before**
extracting it to a temporary directory and running its reviewed local
Python program. It never downloads automatically, accepts only these
two pinned archives, and checks the expected receipt. Python flags are
not a sandbox; only run reviewed code you trust.

| Trial | Fixed ZIP | Result |
| --- | --- | --- |
| Gemini content boundaries | [35 KB](https://raw.githubusercontent.com/aevumworks/handoffcut/4fab937e7057c49cfb78ec3d2f33fe815b8cb83a/examples/gemini-content-trial/gemini-content-trial.zip) | 36 previously captured incorrect native rosters and 36 adapted controls |
| Integer classifier thresholds | [14 KB](https://raw.githubusercontent.com/aevumworks/digitwitness/0c12cd9a04e858e08688cd21ca67556adcc4c0d0/examples/classifier-file-trial/classifier-file-trial.zip) | 8 accepted and 4 rejected previously captured real CSV deliveries |

```sh
python -S -B verify_compact_trial.py gemini-content gemini-content-trial.zip
python -S -B verify_compact_trial.py classifier-csv classifier-file-trial.zip
```

Both run from actual pinned downloads, and the originally reported capture
results are verified locally. A modified archive, wrong trial selection,
or missing ZIP is refused. This is offline replay of recorded synthetic
native SDK results, not a new SDK invocation or production adoption signal.
The two compact files are separate from the 43 full-source-archive registry.
