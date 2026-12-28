# Agent session delivery: bytes are not lineage

An agent can export an exact, fully populated result from the wrong
conversation branch. This [actual consumer workflow](../../.github/workflows/agent-branch-delivery.yml)
uses pinned versions of three Aevum libraries on invented local session
data, without a model call.

| Scenario | BatchReceipt inventory | PackReceipt approved bytes | HandoffCut lineage |
| --- | --- | --- | --- |
| Intended parent, exact export | expected match | expected match | expected match |
| Different parent, identical export | expected match | expected match | expected differs |

The workflow runs actual AdvancedSQLiteSession 0.30.0, creates the
source and competing same-content branch, exports the child prefix and
records independent before/after branch observations. The explicit
branch intent, byte manifest and batch contract are precommitted and
pinned separately. The candidate cannot define its own approval.
Both artifact folders contain exactly the same approved prefix.json.
HandoffCut's independent source-parent receipt is therefore essential.

The observer is serialized and trusted; the recorded operation is
fictional, not an atomic multi-writer database proof. Applications must
protect private observations and use a single session-handle owner.
All three gates should pass for an intended delivery; the negative
control deliberately expects HandoffCut to fail. No API key, inference,
paid service, third-party adoption or automatic retry is claimed.
