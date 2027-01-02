# Original-clock representative-frame schedule

From `motion/`, run:

```sh
python -m three.representative_frames /path/to/script.txt --budget 12
```

The command uses the exact **full-duration** local plan and reports 10–15
actual timeline indexes (or all if shorter). It never changes shot durations
or truncates a gesture to its start, and never launches a renderer or uploads
a script. It prioritizes distinct route/world coverage, then timeline ends
and shot-boundary gaps. Over-budget worlds are explicitly reported as
uncovered, rather than pretending all scenes were sampled.

Each range is one frame in the original global timebase. A future isolated
renderer must use the unchanged plan and the exact range, preserve source
identity/props, and replay intervening simulation ticks. The ranges are
**not a continuous video** and must not be concatenated or advertised as
production proof. The JSON records plan ID, route, shot and a digest of its
world identity, not the raw narration. Existing native smoke workflow and
default rendering are unaffected.
