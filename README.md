<a href="https://github.com/aevumworks/aevumworks/blob/main/WORKBENCH.md">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/aevumworks/aevumworks/main/dark_mode.svg">
    <img src="https://raw.githubusercontent.com/aevumworks/aevumworks/main/light_mode.svg" width="100%" alt="Aevum · Game developer and open-source contributor. Explore webGameLab, HandoffCut, Agent Guestbook, SheetRelink and upstream contributions.">
  </picture>
</a>

### Local tools and reproducible research · 开源工具与实验

- [**AI action-chain receipt**](https://github.com/aevumworks/focusreach/blob/623f67174bf43dbe63b854c5e57729aa0bc1620c/README.md#reuse-the-combined-receipt-on-your-own-local-observations) — check form intent, selected tool ownership, exact parsed arguments and request association in one local command. One source checkout, only jsonschema; no SDK, provider call or dispatch.
- [**BatchReceipt**](https://github.com/aevumworks/batchreceipt) — detect incomplete batch outputs and verify whole-input recovery. [Try the current recovery demo (development source, no install)](https://github.com/aevumworks/batchreceipt/blob/ac534a19e93eece878437310717774c8ead664f4/README.md#try-whole-input-recovery-without-your-files-development-source) · [older beta.2 portable demo](https://github.com/aevumworks/batchreceipt/releases/tag/v0.1.0-beta.2).
- [**PackReceipt**](https://github.com/aevumworks/packreceipt) — verify folders, Python wheels, npm exports and indexed GLB positions against independent receipts. [Download the tested four-receipt trial ZIP](https://github.com/aevumworks/packreceipt/archive/9586b2d83e8b535eb56813857b547d77a54d5b6a.zip), extract, run `python -S -B -m examples.try_receipts` (no install or network; nine verified verdicts). [Receiver review](./RESEARCH.md#run-the-receiver-review). Development source, not a new release.
- **Check Python wheels before installation:** [PackReceipt `wheel-review`](https://github.com/aevumworks/packreceipt/blob/121e450b45cfaa69160dc0f3fa1d3eb1136211a1/README.md#review-a-python-wheel-before-installing-it-current-development-source) — exact RECORD file coverage, SHA-2, sizes, matching compatibility declarations, and optional approved console scripts. Source, zipapp and installed command agree; no wheel execution.
- **Check AI tool arguments before dispatch:** [CueTax receiver argument receipt](https://github.com/aevumworks/cuetax/blob/504895933f842d3aa15b4adf019023d222b363d2/pilots/schema-format/README.md#use-a-receiver-side-tool-argument-receipt-without-an-sdk) — independently approved schema, exact nested numeric values, duplicate keys and raw-versus-parsed comparison. No provider calls or tool execution.
- **Inspect model metadata before downloading weights:** [ONNX public graph preflight](https://github.com/aevumworks/packreceipt/blob/main/examples/ONNX-EXTERNAL-RANGE-REVIEW.md#actual-public-model-graph-metadata-before-external-payload-download) · [Safetensors checkpoint metadata](./RESEARCH.md#check-model-metadata-before-downloading-weights). Reproduce pinned graph declarations locally; no inference or external weights needed.
- [**Three independent AI/data pipeline checks**](./RESEARCH.md#three-independent-checks-for-ai-and-data-pipelines) — exact text equivalence, settled queue delivery, and train/test overlap; independently rerun source ZIP examples.
- [**Find a tool by the problem you’re debugging**](./RESEARCH.md) · [Verified contribution portfolio](./CONTRIBUTIONS.md) · [Creative workbench](./WORKBENCH.md).

Experiments use runnable controls, actual outputs and explicit limits; pending reviews are not presented as accepted contributions.
