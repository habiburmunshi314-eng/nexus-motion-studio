# Verified distinct-batch worker handoff (optional, no render)

Independent per-script lab jobs replan their actors, so an independently
allocated five-script roster is lost unless the exact preallocated plan is
handed to the worker. This helper supplies the existing worker artifact
contract without changing the default script workflow.

From motion/:
```sh
python -m three.distinct_cast_batch --input scripts.json --output batch
# Save the printed ledger SHA-256 receipt independently.
python -m three.batch_handoff --input scripts.json --batch-dir batch \
  --story story-a --ledger-sha256 EXPECTED_HEX_RECEIPT --output new-worker-dir
```
The helper cheaply rebuilds the entire batch with the current exact planner
and actual source pins, validates the independent receipt and every saved
sibling file, and rejects mismatched scripts, source SHAs, routes, captions,
timing, plans, tasks or ledger. It writes the selected story's script.txt,
plan.json, shards.json and lab_plan_manifest.json plus a batch_handoff.json
receipt. No workflow is dispatched; an explicit future worker adapter can
use these standard artifacts instead of independently rebuilding the plan.
The receipt is an integrity hash, not an authentication signature. The caller
must retain the expected SHA independently; the validator must not derive it
from an untrusted edited ledger. Existing single-script behavior is untouched.
No external calls or new renderer were used. Eight real planner/CLI tests
cover five distinct source SHAs, exact walking/door asset reservation, changed
sibling file and shard rejection, receipt and script tamper, missing records,
safe output and failed CLI without partial output.
