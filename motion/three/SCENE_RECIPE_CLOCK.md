# Reusable typed motion recipe clock (opt-in)

`scene_recipe_clock.compile_scene_recipe` is one pure planning seam between
semantic beat/prop extraction and a native continuous-world motion adapter.
It takes a **code-owned reviewed catalog** of exact clip metadata, explicit
actor/model/animation/adapter pins, world adapter/environment/seed pins,
typed stage actions with original captions, and static object identities,
geometry recipes, anchors and explicit introduction. It is not a raw-script
parser and does not approve arbitrary caller-provided catalogs. It never
marks a story or route as verified or authorized.

At the admitted original FPS every clip has an inclusive source endpoint.
The first stage includes source sample zero, and subsequent stages exclude
the duplicate endpoint sample zero from the story clock while making an
actual source-zero vs previous world pose seam check a mandatory obligation.
The compiler will not retime a source, change a clip, silently switch actors
or worlds, insert a freeze, pad requested duration, or bridge incompatible
nominal entry/exit action states. A stage requiring a static prop must name
that exact prior-introduced ID; named objects persist through later stages.
Each introduction requires actual depth visibility proof; each subsequent
world stage demands continuous native world state, persistent geometry,
root/pose/ground/contact evidence. Nominal states and planned geometry
recipes are **not** proof of actual movement, support, or absence of clipping.

`chair_chain_recipe_clock.build_fixed_recipe_clock()` is a separate adapter
for the existing code-owned fixed six-caption proof. It checks reviewed
native source closure before constructing the typed catalog. Its generated
clock, source sample starts, caption hashes, actor/prop identity and lifetime
exactly match the unchanged 392-tick candidate plan. The known actual
native/raster proof remains separate; this module does not change its source,
plan ID, generic planner, scene routes, rendering, or workflow.

Future reviewed action families can feed this compiler with source descriptors
and explicit semantic states rather than duplicating stage-clock arithmetic.
Then the source-specific native adapter must independently verify actual
world-root/yaw/pose seams, ground and object contact tests, geometry identity,
physics, original-clock sparse raster samples and object visibility. Keep
unsupported or ambiguous script semantics and movable-object state changes
held by the existing scene-state ledger until their own actual adapters
provide evidence. The compiler is a reusable scheduling/constraint layer,
not a generic language model, physics synthesizer, or all-story renderer.
