# RAG delivery and evaluation: score only the approved source roster

Two separate gates: **PackReceipt** checks the delivered overflow
window's source ownership, IDs and offsets against an independent
approved capture; **RankLineage** separates chunk-slot recall from
distinct-document recall. The consumer requires provenance before
invoking the scorer and independently checks the chosen evaluation
threshold. This does not infer that a retrieval score is valid merely
because a command returned exit zero.

Download the fixed development source ZIPs:

- [PackReceipt](https://codeload.github.com/aevumworks/packreceipt/zip/3e4bb895fa398fef4cada09dff285245fc71b5c8) SHA-256 `f2499bac7c29e57708628bdbe3be244727af5851977fd03ef3bd4de0861deaab`.
- [RankLineage](https://codeload.github.com/aevumworks/ranklineage/zip/ad3124309c5ba9a91d02f6d77fed454c825e3c42) SHA-256 `a19633ed83e611fa385881840f2f0fb0af1e2105dc1e415fadd2881a3cd8e282`.

```sh
python -S -B examples/rag-delivery-evaluation/check.py packreceipt.zip ranklineage.zip
```

No installation, API, model weights or tokenizer required. This consumer
uses fictional explicit capture records and ranked IDs. The actual native
[Qwen tokenizer study](https://github.com/aevumworks/packreceipt/blob/3e4bb895fa398fef4cada09dff285245fc71b5c8/examples/PADDED-TOKEN-REVIEW.md)
and [sklearn retrieval study](https://github.com/aevumworks/ranklineage/blob/ad3124309c5ba9a91d02f6d77fed454c825e3c42/README.md#retrieval-relevant-chunks-do-not-imply-distinct-document-coverage)
are separately reproducible. Here, the policy is explicit: enough
evidence to examine three distinct documents and recall of all three
approved relevant documents.

| Candidate | Provenance | Scorer | Policy |
|---|---|---|---|
| Complete ranking | pass | adequate evidence, document recall 1 | admit |
| Only first three duplicate-source chunks | pass | document budget incomplete | reject |
| Swapped owners, identical tokens/offsets | reject | not invoked | reject |
| Shifted offsets | reject | not invoked | reject |
| Unknown ranked chunk | pass | invalid evidence | reject |
| Three distinct sources, only two relevant | pass | adequate evidence, recall 2/3 | reject |

Six cases in ordinary and optimized mode: 12 actual provenance and
8 actual scorer CLI invocations. Each input is checked unchanged.
The result prints only fixture labels/counts, not tokens or source
contents. It does not establish a user's ground truth, authenticity of
a supplied capture, semantic relevance, production model quality,
privacy enforcement or an optimal ranking algorithm. The fixture's
chunk IDs are bound to its approved source/window roster; in a
production system the index's stable chunk identity binding needs
independent evidence. View [observed results](observed.json) and
[Linux/Windows CI](../../.github/workflows/rag-delivery-evaluation.yml).
