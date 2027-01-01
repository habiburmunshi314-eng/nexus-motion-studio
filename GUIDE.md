# Nexus Motion Studio • Script to Reel

[Edit script.txt](https://github.com/habiburmunshi314-eng/nexus-motion-studio/edit/main/script.txt) and commit to main. A change to this file starts [Script to Reel](https://github.com/habiburmunshi314-eng/nexus-motion-studio/actions/workflows/nexus-script.yml). Alternatively use Run workflow and paste text in Story. Blank Story reads script.txt. Use only public material. Scripts, run data and output artifacts can be visible to others. No API key needed.

Open the completed run and download Nexus-number under Artifacts. The ZIP contains Nexus.mp4, captions.srt, plan.json and checks.json. The manual strict option rejects text cards before rendering. Plan entries list the selected scene, start frame, duration, rain and parked state. Each new push starts its own job.

## Writing a script

Use English or Roman Hinglish. Separate beats with lines, a period followed by a space, or | on mobile. Keep each line under 11 words when possible. A leading tag on a line overrides keyword matching. Tags are optional. Include actual caption text after each tag. Example for the Story field

    [forest] Pahadon mein baarish ho rahi thi. | [truck] Ek gaadi sadak par ruki thi. | [disc] Upar se ye saucer lagti thi. | [satellite] Asli satellite orbit mein tha.

Text timing uses word count and line length, typically 1.7 to 4 seconds per beat. Limit 300 seconds. Split longer stories. No voice or music. No upload to social networks. No external generative service. A text card is an explicit fallback. Review plan.json for mismatches. Keyword recognition is limited, especially for ambiguous subjects, negations and pronouns.

## Scene and motion checklist

| Tag | Rules and checks |
|---|---|
| truck | Pickup with four rotating wheels. Distance integrates 3 m/s² for two seconds, then 6 m/s. Radius 0.42 m. Rotation follows distance over radius. Check the lowest wheel vertex within 1.5 mm of the flat road. Body settles independently. Parked, khadi, khada, ruki, ruka stop movement. Wet shots add spray and red reflections. |
| disc | Static dish-built saucer with four posts. Post bottoms at ground zero and tops at 1.50 m touch the bearing surface. Camera arcs around the model. No lift-off. |
| satellite | Separate orbital satellite with panels and a dish. Camera and model rotate over a stylized planet. No terrain contact, tyre effects or rain in space. |
| sea | 19 wave components with gravity-based dispersion in screen units, foam at steep crests, mist. |
| forest, road | Night ridge and receding forest layers, eased camera and spring bend with anchored tree bases. Rain or baarish enables rain for following outdoor scenes. Dry or rain stopped resets it. |
| house, walk | Blender cabin, crosswind smoke. Walk adds an anonymous articulated silhouette with alternating planted boots. |
| room, letter | Blender interior with a 76 cm tabletop, lamp, angled chair and paper. Chair clearance checked at construction. |
| wheel | Stylized locomotive linkage with moving connecting rod. |
| space, card | Drifting starfield or moving graphic with the caption. |

This is a hybrid renderer. Truck, dish and satellite use a CPU triangle rasterizer. Interiors and house use rendered plates. Terrain and atmospheric effects use procedural layers. Camera easing and parallax are approximations. The pickup is a flat-road model with a stylized settling motion. It does not solve off-road suspension, crashes or deformable mud. Wind, water and orbit are visual approximations. Human contact, clothing, smoke and all possible object collisions are not fully simulated. The checks cover known geometry and MP4 decoding. Review the finished cut before publishing.

## Reproducing a run

The workflow lists dependencies and commands in order. Run them from motion/ on Linux with Python 3, NumPy, Pillow, DejaVu Sans, FFmpeg, g++ and Blender 4.3. Re-run with the same script to reproduce the plan. The existing Loop 100 and Library preview workflows remain separate.

## Locations and actions

Start with the place, then specify what moves. The planner tracks a subject and a setting separately. For example,

    Registan mein ek truck chala. | Woh ruk gaya. | Shehar mein ek gaadi chali. | Samundar mein ship doob gaya.

For predictable cuts, write one action per line and repeat the subject when changing places. Some transitions after commas and words like phir can split a shot. Short references like woh can carry forward the last subject. A script-specific seed controls procedural variations. Within a script, repeated visits to the same setting reuse its layout. Different names for two cities do not currently produce two independently tracked cities. Layout changes are strongest in the procedural sets. The cabin, letter and room still use their own fixed models.

| Optional tag | Intended visual |
|---|---|
| [city] | Street with buildings, windows and lamps |
| [village] | Smaller houses with gable roofs along a lane |
| [desert] | Sandy ground, scattered stones and ridges |
| [pyramid] | Sandstone stepped pyramids |
| [ice] | Snow and ice formations against distant peaks |
| [mountain] | Rocky alpine backdrop with foreground peaks |
| [library] | Aisle of bookshelves |
| [book] | A page turns on a library desk |
| [plane] | Flight over a landscape |
| [ship] | Vessel on waves. Use doob gaya or sinking for descent |
| [blackhole] | Stylized accretion disk graphic |

Prefer [truck] Shehar mein gaadi ruki thi. for a parked pickup in a city. A location tag alone selects a landscape. The labels day, night and twilight influence procedural sky and lights in supported locations. Weather is tracked separately. Scene tags override the subject selection. These are stylized templates, with no factual reconstruction of a named real location. The ship uses animated tilt and a water mask, not a fluid solver. Plane motion follows an authored path. The optional strict check only detects text cards, not every semantic mismatch. Inspect location, scene, layout, action, wet and parked fields in plan.json before posting.

The previous three-shot input is in physics-example.txt.
