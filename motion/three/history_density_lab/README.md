# Dormant history density planning, source only

Use exact previously verified sibling history_data_lab and history_facade_data_lab. No renderer/visual asset or production route. This module reconstructs the pinned seed's original organic cells and verifies roads/plaza identity; only fills unused source-cell plots. Original authored plots, roads, widths and plaza preserved bit-for-bit. Minimum new footprint clearance 0.35m against all roads/plaza, 0.43m building separation during allocation, narrow lots two storeys minimum. Actual prior facade adapter rechecks true aperture/trim, road union and metric UV, and 1.5m actor corridor.

Candidate route uses whole connected existing road segments (25–40m, no denominator shrinking, no repeated edge), counts each physical facade once on best edge, validates 60–85% coverage, requires at least five qualifying facades and 48% minimum frontage for route segments >=4m. Impossible seeds explicitly HOLD and return original plan unchanged. All results keep visual_hold=true; pilot/render, actor motion, visibility and historic terrain are not proven.

Run in separate CPython 3.12.16 with requirements.txt:
    python density_infill.py --plan <existing-plan.json> --out <new-data.json>
    python tests/test_density_data_lab.py
Tests require prior exact sibling source, optionally HISTORY_PLAN_LAB and HISTORY_FACADE_LAB paths. Output CLI refuses existing or outside cwd. HOLD exits nonzero. No data images or generated assets bundled.

Root integration additionally verifies exact committed sibling wrapper hashes before importing either data lab; changed wrappers fail closed.
