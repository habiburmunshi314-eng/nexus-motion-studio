# Numeric review of explicitly identified frame regions

```sh
cd motion
python -m three.visual_review candidate.jpg --regions regions.json
```

The JSON file is a local array of region descriptions, for example:

```json
[{"name":"reflective water","box":[0.53,0.606,0.61,0.619],"expected_detail":true}]
```

Coordinates are normalized to the original image. The caller must select
regions where detail is actually expected; a black hole, night shadow or
silhouette may legitimately be dark. Measurements include luma percentiles,
near-black and near-white fractions, variance and edge signal. The tool flags
nearly uniform or clipped **expected-detail** regions for review; it does not
identify objects, judge aesthetics, validate motion or prove quality. Exit 2
means numerical warning(s), not automatically rejected production footage.

Verified regression case: the actual black-puddle frame from public rain run
53278332293 and the repaired same-camera frame from 53279339056. Three
caller-selected puddle ROIs were 100% near-black before the fix, median
luminance 0.72–1.50 (0–255), and flagged flat; after the fix, medians rose to
14.80–37.82, and all three cleared the numerical warning. Independent visual
inspection confirmed reflected forest/sky. No images are embedded in source.
