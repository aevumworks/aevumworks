# Start with a real problem · 从一个真实问题开始

**Just identify already-downloaded ZIPs?** Open the [offline archive inspector](https://github.com/aevumworks/aevumworks/blob/433718158fab4745ac8543de84437909acbcfcc6/trial-inspector.html) (click Download raw file, then open the saved HTML in your browser). All processing stays local. [Browser evidence and limits](TRIAL-INSPECTOR-DEVELOPMENT.md). A match identifies bytes; it does not run or verify trial results.

Choose **one** row. Download its pinned source ZIP and [verify_trial.py](verify_trial.py) from this profile. No installation or account; these five trials need only Python 3.10+ on the documented local runtime.

| Your job | Trial ZIP | Local run time* | What it catches |
| --- | --- | ---: | --- |
| Research deliverables / 科研交付 | [packreceipt · fixed ZIP](https://github.com/aevumworks/packreceipt/archive/9ef762962c16e89213542ad174ebaae9c31280e3.zip) | 1.7 s | Catch stale notebook output, repeated random blocks or omitted artifacts even after a mistaken manifest freeze. |
| Batch outputs / 批处理 | [batchreceipt · fixed ZIP](https://github.com/aevumworks/batchreceipt/archive/609564bcba45bdf89cd0a8b0ed6e1fcced7b016d.zip) | 2.0 s | Detect missing and duplicate IDs in a 50,000-row delivery. |
| Agent handoff / 智能体交接 | [handoffcut · fixed ZIP](https://github.com/aevumworks/handoffcut/archive/e114e0e96857eeccf6a5d83e4e5f574948631acb.zip) | 1.5 s | Check whether the first requested action matches its approved arguments. |
| Evaluation / 模型评测 | [ranklineage · fixed ZIP](https://github.com/aevumworks/ranklineage/archive/690bb5cf0fba523d8363ce9aa88dd14b703b0519.zip) | 0.4 s | Reject a score whose required statistical evidence is missing. |
| Media delivery / 音视频 | [cadencewitness · fixed ZIP](https://github.com/aevumworks/cadencewitness/archive/fd27f271ed94c49c5f24dad707e8e343dfb4ed21.zip) | 0.9 s | Check exact audio duration, samples and missing output. |

Run the matching command with the actual downloaded filename:

```sh
python -S -B verify_trial.py packreceipt-research-delivery packreceipt.zip
python -S -B verify_trial.py batchreceipt-jsonl-roster batchreceipt.zip
python -S -B verify_trial.py handoffcut-first-action handoffcut.zip
python -S -B verify_trial.py ranklineage-statistical-evidence ranklineage.zip
python -S -B verify_trial.py cadencewitness-wav-delivery cadencewitness.zip
```

*One sequential local Linux/Python 3.12.16 run on January 1, 2027: all 43 verified source archives, 25,494,639 source archive bytes, 63.083 seconds total measured trial execution, median 1.263 seconds. The five options above previously totaled 6.556 seconds and 3,165,024 archive bytes in a separately timed selected-set run, which also matched all five. Download time, hardware, filesystem and OS vary; the timings are observations, not a guarantee or throughput benchmark. [Full measured rows](quickstart-local-timing.json) · [selected-set timing](quickstart-selected-timing.json). Each underlying result digest matched its independently captured receipt.

**Review office deliveries offline.** Separate from the 43-entry archive registry, [download the pinned Office kit source ZIP](https://github.com/aevumworks/batchreceipt/archive/51a72314bc191b7aca55e9763ff15d3b9e4c0b47.zip). Extract it, then run:

```sh
python -I -S scripts/build_office_kit.py --out office-kit.pyz
python -I -S office-kit.pyz --demo
```

No Pandoc, Office, account or dependency installation. The 207,735-byte deterministic Python app bundles four actual synthetic Word/PowerPoint files; the five-job plan intentionally finds two matches, two differences and one missing file (exit 1). The same app checks your own explicit, pinned plan without writing to your documents. [Guide, receipt and limits](https://github.com/aevumworks/batchreceipt/blob/51a72314bc191b7aca55e9763ff15d3b9e4c0b47/examples/OFFICE-DELIVERY-REVIEW.md).

**Prefer a reusable local data CLI?** Separately from the 43-entry trial registry, [download the fixed DigitWitness kit source ZIP](https://github.com/aevumworks/digitwitness/archive/a21826eeaaa7b4604028325d40c8232971709872.zip), extract and run `python -S -B try_data_kit.py`. This nine-invocation demonstration checks recorded numeric serialization and hierarchical CSV loss errors, plus CSV source identity. Build the 37,947-byte offline application with `python -I -S build_data_kit.py --out digitwitness-data-kit.pyz`; see [its supported commands and contract](https://github.com/aevumworks/digitwitness/blob/a21826eeaaa7b4604028325d40c8232971709872/DATA-KIT.md). Both Windows and Linux kit CI passed; the source build is not a registry release.

For local model deployment, try the [fixed model-input ZIP](https://github.com/aevumworks/packreceipt/archive/7547a5b348fd33302f808d5679a7af8ab4b0521f.zip) with `python -S -B verify_trial.py packreceipt-model-input packreceipt.zip` (4.177 s observed locally; no model weights or GPU needed).

**Find a Chinese character in OCR output.** [Download the 24.7 KB kit](examples/portable-ocr-search/ocr-search-kit.zip), extract and run `python -S -B ocr_box_search.py ocr-box-demo.json --query 卡`. [Guide and checksum](examples/portable-ocr-search/README.md). No OCR engine or photo upload; separate from the full-source registry.

**Check declared causal AI outputs offline.** [Download the 16 KB three-control kit](examples/portable-causal-prefix/causal-prefix-kit.zip), extract it and run `python -S -B try_causal_prefix.py`. Captured native ONNX outputs distinguish changed prefixes from inconclusive constant outputs. [Guide and checksum](examples/portable-causal-prefix/README.md). Separate from the source registry.

**Ready queue to accepted artifact.** [Try the combined local task-delivery gate](examples/agent-ready-delivery/README.md). Six fictional end-to-end scenarios check a pinned plan, artifact and graph revision before advancing a successor. No packages or actual dispatch; separate from the 43-entry source registry.

**Two tiny research trials, one verifier.** [Gemini content boundary and integer classifier CSV](COMPACT-TRIALS.md): download either fixed compact ZIP and verify the expected receipt without installing either SDK. Separate from the 43 source archives.

For the complete catalog use [43 verified trials](QUICKSTART-VERIFICATION.md), or discover exact pins and commands locally with `python -S -B verify_trial.py --describe TRIAL_NAME`. Nothing downloads or executes automatically. To measure your own explicitly selected group, see [timed trial-set runner](QUICKSTART-TRIAL-SET.md). These are synthetic validation fixtures, not evidence of production success or actual adoption.
