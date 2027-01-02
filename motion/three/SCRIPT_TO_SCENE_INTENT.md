# Bounded script-to-procedural-intent adapter, lab only

Original source-only adapter for recognized short natural captions. Existing
procedural intent compiler, planner, route registry, source-recipe clock and
production render workflow remain unchanged. Reviewed exact lab commit
`2cd357e1ea16a84414a1ecc19cbd86a818295755`:

- procedural_scene_intent.py blob `b2c96c045d8a6e4d8b1dd0e7dd0e42c80883438d`.
  This revision only permits realistic actor style; the adapter obeys it.
- story_context.py blob `ac60f94c9ca4d60af0902725113ef1befabfc784`:
  narrow explicit context, not arbitrary pronoun resolution.
- plan_lab_job.py blob `40d70aebcde70851d3552b86a068f4427c60cbfb`:
  route-bound native plan/shards must not be bypassed.
- scene_recipe_clock.py blob `1123801c88d08bc0cce76ebe2b14a5c9e36e6162`:
  real animation source duration and semantic state table, which the intent
  adapter does not manufacture.

## Recognized caption examples

```
In a vast ancient dense tropical forest called cedar with a tree and a boulder beside a stream in daylight, Arin walks forward for 2 seconds.
Then they stop.
Arin turns left.
Arin walks forward for 3 seconds.
In a wide medieval grassland called field, Arin waits.
Back in cedar, Arin walks forward.
```

Roman Hinglish:

```
Ek bade pracheen ghane jungle naam vanpath mein, Nira 3 second aage chalti hai.
Phir woh rukti hai.
Phir Nira baayen mudti hai.
Phir Nira aage chalti hai.
```

The parser matches the entire single action caption, optional location and
context prefixes, in a closed grammar. It never accepts input because one
keyword matched. Unrecognized or ambiguous text holds the entire script.
Recognized biome alternatives: tropical forest/jungle, temperate woodland,
mountains/mountain valley and grassland. Era is explicit: prehistoric, ancient,
medieval, early modern or modern (bounded Roman equivalents). Scale small,
wide, vast defines a new deterministic procedural world extent and distant
scene range (36–180m foreground; 700–5200m distant). Default wide if not
specified. Dense jungle requests up to 97% vegetation coverage in its intent,
not measured scene foliage. Optional stream/pond, day/overcast/dusk and
initial uniquely named types of static objects (tree, boulder, hut, bench,
well, wooden cart). No moving prop or interaction is inferred.

The first caption must establish an era and biome. An explicitly named adult
or indefinite known role (traveler, guide, villager, explorer, merchant,
herder, scholar) establishes the single cast identity for that world. New
names must be capitalized, roles need an indefinite article on introduction.
One actor per persistent world only; different actors in explicitly new
worlds are allowed. Revisit using the explicit named world and same named
actor or known contextual role; ambiguous pronouns across world cuts hold.
English singular they and Roman woh/wo only resolve same-world context.
The actor schema currently cannot specify sex, age below adult, real-person
likeness, historical costume or facial animation; explicit requirements for
these are unsupported and must not be mapped to generic body geometry.
Roman grammatical action endings do not establish a rendered gender.

## Reusable intent and limits

Call `script_to_intent(script)` or `compile_scripts([script1,...])` for up to
five text scripts. The original caption text is retained, both the explicit
intent and existing compiler output returned, with
`native_render_authorized: false`. Deterministic story hash and name derive
identity and realistic cast design, world seed and original geometry
parameters. Reuse an explicit story ID only for intentional same-story identity.
Independent scripts derive different automatic IDs and the existing
`compile_batch` validates distinct design hashes. This is not evidence that
actual rendered characters are distinct.

Movement intents are only idle (including wait/stop), walk forward, and
90-degree left/right turn. Default two seconds per caption unless a recognized
explicit 1–10 second duration is present. Duration defines intended action
ticks at 30fps, not actual voice or ASR results. Walk uses a bounded planned
speed and +Z-forward heading. Stop/turn pose transition is not native proof.
World clocks and actor root pose persist on revisit. Random object appearance,
cast spawning and location ambiguity hold. Camera choices use a deterministic
fixed or dolly intent and explicit editorial cuts when reframing, not native
clearance or occlusion evidence. Existing compiler validates all output.

A direct native adapter is **not yet possible**: this IR requires actual
procedural generation of terrain/forest meshes/materials at the requested
extent and seeded layout, source-pinned rig/wardrobe/appearance bindings for
each cast identity, reviewed walk/stop/turn native transitions and animation
clock, terrain support/collision, static object generation/persistence,
camera clearance/framing plus source licenses. Required evidence is already
returned by the existing compiler. Bind these deliberately, verify 10–15
representative real frames and actual transition ticks, then separately
approve a native route. Never render a superficially similar existing preset
or repurpose the dormant F01 exact motion fixture across arbitrary actors.
No new media, network, provider, model, source import, native render,
production route selection or remote workflow required by this adapter.

Run:

```sh
python -m unittest discover -s motion/tests -p 'test_script_to_scene_intent.py' -v
```

Tests contain five different synthetic multi-shot scripts and hold malformed
or unsupported captions, incorrect actor and world resets, ambiguous revisit,
negative/unsupported actions, moving/duplicate props, invalid duration,
boundary overflow, duplicate independent story IDs and unknown reference.
These tests prove the planning adapter and compiler only, not visuals,
physics or arbitrary-language generation.
