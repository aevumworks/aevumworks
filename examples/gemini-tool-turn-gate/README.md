# Agent continuation: tools, system instruction and prior turns must survive

An agent can return “finished” even when a subsequent request changes
the earlier context, tool declaration or system instruction. These are
independent identity checks. This example connects three actual public
CLI receipts without copying their implementation:

- [CueTax](https://github.com/aevumworks/cuetax/tree/7aaee9c06cda7049a5965754c3bbdb6ebddadbcc/pilots/tool-roster-budget)
  checks selected tool names and complete ordered declaration payloads
  in each request, plus the exact text-only system instruction in the
  complete request sequence.
- [HandoffCut](https://github.com/aevumworks/handoffcut/blob/f813ad241fa6bf9fa019244509aa32ae50c028c3/examples/GENAI-AFC-TURN-REPLAY.md)
  checks the initial and appended function call/response turns.

Actual Google GenAI 3.12.0 and HTTPX2 2.18.2 capture 24 fictional
sync/async automatic continuation invocations (48 mock HTTP requests):
two context representations × two tool descriptions × three instruction
variants × sync/async. The only executed tool echoes a fictional string.
All native conditions return the mock finished response.

Selected cases (each native combination is repeated in both modes):

| Context / declaration / instruction | First, second declaration | Turn | Instruction | All three |
| --- | --- | --- | --- | --- |
| Dict / approved / approved | 0, 0 | 1 | 0 | no |
| Typed / changed / approved | 1, 1 | 0 | 0 | no |
| Typed / approved / changed | 0, 0 | 0 | 1 | no |
| Typed / approved / missing | 0, 0 | 0 | 2 | no |
| Typed / approved / approved | 0, 0 | 0 | 0 | yes |
| Synthetic change only in second declaration | 0, 1 | 0 | 0 | no |
| Synthetic missing second request | 0 | 2 | 2 | no |
| Synthetic changed second instruction | 0, 0 | 0 | 1 | no |
| Synthetic missing second instruction | 0, 0 | 0 | 2 | no |

The four synthetic cases edit recorded fictional captures, not live
requests. They verify that accepting the initial request is insufficient.
The combined normal and optimized Python replay yields 56 verdicts:
4 exact, 52 not accepted, 110 individual declaration checks and 56
each of the turn and system instruction checks.

A zero status denotes exact identity under a scoped contract, not
semantic equivalence or evidence that a model followed an instruction.
This is **post-capture qualification**, not authorization or automatic
dispatch prevention. Direct AFC executes only the invented local
function; the SDK recommends its chat interface for AFC. No model,
provider API, account, private data or real-world action is involved.

## Run all three checks without an SDK or adapter

Download these exact independently pinned archives:

- [CueTax source ZIP](https://codeload.github.com/aevumworks/cuetax/zip/7aaee9c06cda7049a5965754c3bbdb6ebddadbcc)
- [HandoffCut source ZIP](https://codeload.github.com/aevumworks/handoffcut/zip/f813ad241fa6bf9fa019244509aa32ae50c028c3)

From the profile repository root, Python 3.10+:

```sh
python -S -B examples/gemini-tool-turn-gate/check.py cuetax.zip handoffcut.zip
```

Exact archive SHA-256 is checked before extraction. The example uses
independent authored contracts and the [recorded fictional capture](captured.json).
[Expected receipt results](observed.json).

For a fresh native offline replay:

```sh
python -m pip install google-genai==3.12.0 httpx2==2.18.2 pydantic==2.14.4 google-auth==2.63.7
python -B examples/gemini-tool-turn-gate/native_replay.py > captured-native.json
python -S -B examples/gemini-tool-turn-gate/check.py cuetax.zip handoffcut.zip --capture captured-native.json
```

The [cross-platform CI](../../.github/workflows/gemini-tool-turn-gate.yml)
verifies the exact captures and receipts, and separately replays the
native SDK on Linux.
