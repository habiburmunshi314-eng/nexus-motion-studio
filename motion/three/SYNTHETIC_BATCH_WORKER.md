# Optional public synthetic distinct-batch worker proof

The reusable lab workflow now accepts **only through workflow_call** two
optional empty-default inputs, synthetic_batch_json and synthetic_batch_story.
Both must be provided, the JSON must be an object of exact reviewed public
synthetic fixture IDs and matching frozen text, and smoke_frames must be 1–12
per caption shot. Arbitrary/private scripts, conflicting ordinary script or
optional wardrobe/synonym settings, duplicate IDs, and nonfixture keys are
held. The existing non-batch default uses the old planner and artifacts.

The selected story is not independently recast: the adapter plans the full
batch, validates the full saved bundle against current source pins and its
ledger receipt, then asks the ordinary proof planner to cap/rebase the
selected story's caption timeline. It reassigns exactly the reserved source
using the route-specific eligible plan guard, validates final routes and pins,
and recomputes the capped plan ID. It emits the same normal plan artifacts,
matrix and needs outputs, plus a separate synthetic-only batch handoff receipt
with full and capped plan IDs. No new render implementation is used.

Optional manual wrapper nexus-synthetic-batch-proof.yml contains only the
five synthetic fixtures. It has workflow_dispatch plus a branch/path-specific push trigger for this wrapper on the public quality lab branch, no schedule, and
selects the male-wave story with exactly one planned frame/shard. The actual
verified plan reserves Male_Adult_04. This wrapper is a native smoke entrypoint;
committing this wrapper on the quality lab branch triggers its one-frame smoke. Current isolated proof here is planner-only; no workflow has yet been dispatched by this patch author.

For a real private batch, use the local distinct_cast_batch/batch_handoff
workflow instead: this public adapter intentionally cannot accept private
scripts or arbitrary user text. Any future private execution adapter must
have separately authorized storage/runner scope and keep private scripts
out of public inputs, logs and artifacts.
