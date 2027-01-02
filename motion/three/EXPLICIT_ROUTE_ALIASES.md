# Explicit generic route phrase equivalents (opt-in only)

The local offline preflight uses the existing real planner, not a generated video. No private input, network upload, or native render was used. These exact full-clause English/Roman-Hinglish equivalences preserve raw captions, frame calculation, original script-derived world seeds, and route/world identity. Existing canonical predicates must accept the matching canonical equivalent, and the original clause must not already be accepted. No open text slots, names, extra actors, hidden exclusions, arbitrary keywords or new assets are inferred. The fort marker is recomputed from its raw caption by its existing final/native contract, and conflicting route flags fail closed.

Default semantic_synonyms=false is unchanged. Existing waterfall/ocean aliases remain available opt-in; no other route was broadened.

| Target route | Exact example | Old preflight | Opt-in route / full plan frames |
|---|---|---|---|
| civilian_ferry | A car-carrying ferry glides across tranquil coastal waters at dawn. | held | civilian_ferry / 126 |
| civilian_ferry | Savere shaant samundari tat par gaadi wali ferry chalti hai. | held | civilian_ferry / 118 |
| civilian_ferry | A civilian ferry glides along quiet coastal waters at dawn. | held | civilian_ferry / 118 |
| city_bus | At dawn, a municipal bus drives along a quiet dry road. | procedural | city_bus / 139 |
| city_bus | Savere shehar ki sookhi sunsaan sadak par bus chalti hai. | held | city_bus / 118 |
| city_bus | A municipal bus rolls on a quiet dry street in daylight. | held | city_bus / 139 |
| windmill | A traditional wind-powered mill turns in a mountain meadow at daybreak. | procedural | windmill / 144 |
| windmill | Savere pahaadi maidan mein purani hawa ki chakki ghoomti hai. | held | windmill / 118 |
| historical_fort | Imagined old stone fortress courtyard in daylight. | held | historical_fort / 94 |
| historical_fort | Kalpanik patthar ke kile ka aangan din mein. | held | historical_fort / 97 |
| historical_fort | A fictional stone fort courtyard at dawn. | held | historical_fort / 86 |

Result: 0/11 exact target routes on old default (9 held, 2 generic procedural), 11/11 exact target routes with explicit opt-in. This is routing coverage only, not visual or motion proof. 26 named/actual-event, negative, contradictory, forced-mismatch and unsupported contexts remain exactly the same default/opt-in outcome. Default output plans, tasks, manifests and errors matched byte-for-byte across 46 test inputs. Three additional existing route descriptors (14 total, preserving eleven existing including male sit transition) (ferry, old windmill, fictional fort) bind the exact audited local provenance manifests and original route verifiers to read-only registry metadata. City bus already had a descriptor. No route automatically invents a named vessel, event, historic fort or location reconstruction.

Use the existing local script_preflight.py --semantic-synonyms script.txt and build(raw, semantic_synonyms=True). This does not turn on the flag for production or ordinary workflow runs. Current full-duration route world caps still apply.
