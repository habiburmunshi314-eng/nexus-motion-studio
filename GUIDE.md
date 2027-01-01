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
