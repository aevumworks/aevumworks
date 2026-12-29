# Agent continuation: both the approved tool and the prior turns must survive

An agent can return “finished” even when the next request changes
the earlier context or the available tool's declaration. These are
independent failures. This example connects two actual open-source
receipts without copying their implementation:

- [CueTax](https://github.com/aevumworks/cuetax/tree/689e0432de4667fb57440134fdef66f677dfe43b/pilots/tool-roster-budget)
  verifies exact selected tool names, ordered declaration payloads and
  independently retained approvals in **both** requests.
- [HandoffCut](https://github.com/aevumworks/handoffcut/blob/f813ad241fa6bf9fa019244509aa32ae50c028c3/examples/GENAI-AFC-TURN-REPLAY.md)
  verifies the initial and appended function call/response turns, not
  just the last reply.

Actual Google GenAI 3.12.0 and HTTPX2 2.18.2 captured eight fictional
sync/async automatic continuation invocations (16 mock HTTP requests).
The only executed tool echoes a fictional string. The four native
conditions below occur in both modes, and every one returns the mock
finished response.

| Context representation / declaration | First, second declaration check | Turn check | Combined |
| --- | --- | --- | --- |
| Dict / approved | 0, 0 | 1 | no |
| Dict / changed description | 1, 1 | 1 | no |
| Typed / approved | 0, 0 | 0 | yes |
| Typed / changed description | 1, 1 | 0 | no |
| Synthetic change only in second request | 0, 1 | 0 | no |
| Synthetic missing second request | 0 | 2 | no |

The last two negative controls modify the **recorded fictional capture**,
not the SDK or a live request. This independently demonstrates why a
check only on the initial request or only on the context is insufficient.
The combined CLI replay in normal and optimized Python produces 20
verdicts: four exact, sixteen blocked, 38 declaration checks.

This is **post-capture qualification**, not an authorization mechanism
or automatic dispatch guard. Native AFC executes only the invented local
function; the SDK warns against direct AFC in Models.generate_content.
No real model, provider API, account, customer data or action is involved.
Tool payload identity is structural, not semantic schema equivalence.

## Run the combined check without an SDK or adapter

Download the two exact independently pinned source archives:

- [CueTax source ZIP](https://codeload.github.com/aevumworks/cuetax/zip/689e0432de4667fb57440134fdef66f677dfe43b)
- [HandoffCut source ZIP](https://codeload.github.com/aevumworks/handoffcut/zip/f813ad241fa6bf9fa019244509aa32ae50c028c3)

From this repository root, Python 3.10+:

```sh
python -S -B examples/gemini-tool-turn-gate/check.py cuetax.zip handoffcut.zip
```

Exact archive SHA-256 is checked before extraction. The example runs
both pinned CLIs against [the fictional captured requests](captured.json)
and independent approvals authored in the script. [Recorded verdicts](observed.json).

For a fresh native offline replay (requires the exact SDK dependencies):

```sh
python -m pip install google-genai==3.12.0 httpx2==2.18.2 pydantic==2.14.4 google-auth==2.63.7
python -B examples/gemini-tool-turn-gate/native_replay.py > captured-native.json
python -S -B examples/gemini-tool-turn-gate/check.py cuetax.zip handoffcut.zip --capture captured-native.json
```

The [cross-platform CI](../../.github/workflows/gemini-tool-turn-gate.yml)
validates the exact captures/receipts and native replay separately.
