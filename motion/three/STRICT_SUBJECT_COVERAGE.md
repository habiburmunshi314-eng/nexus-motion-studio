# Optional strict subject-coverage preflight (offline only)

From motion/, use:

```sh
python -m three.script_preflight local_script.txt --strict-subject-coverage
```

Optional --semantic-synonyms remains independent. The default preflight
output/status/exit behavior, plan builder, workflow, renderer, captions and
world layout are unchanged. No source text is uploaded or returned as a
requirement excerpt.

The strict coverage report separates three kinds of evidence:
- Registered exact route contract checked: an existing route guard and
  applicable immutable registry metadata were verified. This is still NOT
  evidence that every subject is depicted or that a video was rendered.
- Explicit bounded route guard checked, not catalog verified: the live
  existing route guard admitted this shot but no checked registry descriptor
  is available.
- Generic environment/actor only: procedural landscape, generic grounded
  actor or crowd. An exact environmental overlay (e.g. mist) may be listed
  separately without claiming subject coverage.

Five known unsupported visual requirements are currently screened in
original complete clauses rather than split captions: horse/carriage,
volcano eruption, fish swimming, actual object pickup, and bridge crossing.
The lexical patterns cover bounded English and Roman Hinglish evidence.
They require a short local subject/action relationship, ignore clear nearby
negation, and avoid common false matches (pickup truck, picking up speed,
unrelated swimming action, already holding phone/cup, etc.). They are not a
general semantic parser. Absence of a flagged requirement does not prove
that the visual subject is supported. Findings include only line/clause
indices and requirement IDs, with a bounded list and exact omitted count.

If a valid plan contains one of these known gaps, strict status becomes
visual_review_held and CLI exits 2; the original valid plan status, plan ID,
routes, frames, and diagnostics are preserved for review. Existing rejected
plans remain rejected and may also contain a known-gap report. Generic
landscapes without those requirements remain valid but explicitly generic.
A valid exact route elsewhere does not clear an unsupported requirement.
None of the five currently has an approved exact same-clause capability
mapping; future integrations must add and test such a reviewed mapping,
not clear requirements merely because a route name exists.

Actual 30-clause offline audit: default results byte-identical before/after
(SHA-256 552e14f88864de4b4229a1da258162001bd757a7145f9067c41bd28c90399dae).
Strict result: 16 valid plans, 9 already rejected, and all 5 former false
green plans held (bridge crossing, horse/carriage, object pickup, erupting
volcano, swimming river fish). No native render or visual quality claimed.
