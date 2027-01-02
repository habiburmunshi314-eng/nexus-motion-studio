# Five-story synthetic source-identity smoke, optional public lab only

The original single-story synthetic proof remains unchanged. Its per-caption
smoke limit can produce multiple one-frame shards for long captions. This
new exact-five flag instead creates an explicitly **one-frame total** setup
and identity smoke per selected fixture, after the full five-script batch
is validated and the selected ordinary capped proof is built. Only the
first existing caption shot is retained; the full synthetic script and
full-plan receipt remain immutable. No claim of full gesture, walking,
door contact, drinking performance, or production quality from one frame.

All five fixture IDs and exact frozen text are required, cap exactly one,
and no private scripts/default planning options can be combined. Each
selected worker deterministically reconstructs the same complete batch
ledger, preserving its reserved actual model: male cup M01, male walk M12,
female cup F01, female door F08, male wave M04 (five distinct source SHAs).
Current local full ledger receipt: d75450a937f360a832f759fbd3a3ec7025b6d5a50cd63a6f87dc89d6643e4e07.

The separate wrapper calls the existing reusable worker in a five-story
matrix (max-parallel 5, fail-fast false). It produces **five independent
one-frame native render jobs**, not one 5-frame render and not five full
clips. The existing per-story plan, cast, render and join stages mean 20
ordinary worker jobs plus one lightweight final aggregate audit (21 jobs
total). Runner capacity can still limit simultaneous execution.

GitHub concurrency groups permit only one running member and normally
one pending member, so the previous shared group could cancel pending
siblings. Also the reusable matrix calls share a run ID; artifact names
must be unique in upload-artifact v4. The opt-in mode suffixes the reusable
concurrency group by story and all upload/download artifact names and join
patterns by run attempt + story. Normal and single-synthetic jobs keep
their original names. The aggregate audit uses explicit artifacts rather
than reusable matrix outputs (which would expose only the last completion).
The current attempt is isolated; rerun all five for a fresh aggregate if
one attempt is incomplete. No accidental mixing of previous attempts.

The wrapper has a quality-lab-only branch/path push trigger for this exact
wrapper, and manual dispatch. Committing the wrapper on that branch can
start the proof; this isolated patch itself did not run or dispatch it.
After all five join successfully, a lightweight audit downloads only the
five small planner receipts and five small joined native manifests, not
the MP4s. It independently rebuilds the exact batch, checks a common
ledger and expected plan IDs, actual actor/model SHA, full native first-frame
row evidence through existing Rocketbox/walking validators, and five
unique source models. The output is an aggregate audit JSON. Missing,
duplicated or inconsistent artifacts fail rather than claiming success.

Current isolated checks are real plan/CLI tests and structural synthetic
audit fixtures only, no native render. Native identity/setup success is
reported only after actual worker and aggregate jobs complete. Do not put
private or arbitrary user text in any public workflow input.

References (official behavior): https://docs.github.com/en/actions/reference/workflows-and-actions/contexts
https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency
https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows
https://github.com/actions/upload-artifact/blob/main/README.md
