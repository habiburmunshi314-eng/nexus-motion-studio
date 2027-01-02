# Local script preflight (no render)

From `motion/`, run:

```sh
python -m three.script_preflight /path/to/script.txt
```

It uses the exact full-duration lab planner. Optional flags are
`--textured-lead`, `--textured-forest`, and `--semantic-synonyms`.
No network calls, source uploads, media generation, or renderer launch.
Exit 0 means a route plan is valid; exit 2 means it was rejected. Successful
reports include per-route frame counts, shard count, actor IDs and available
exact source models; generic routes are identified separately. It is not a
quality or coverage guarantee for the visual meaning of arbitrary text.
Rejected reports explain the full-plan failure and show at most 32
independent line diagnostics; neither isolated success nor omission means
the entire script is renderable. No silent replacement or removal of
unsupported clauses.

Regression: an explicit fictional stone fort courtyard after a sea/ferry
shot starts a fresh world instead of inheriting sea geography; the existing
standalone fort smoke plan ID stays byte-identical.
