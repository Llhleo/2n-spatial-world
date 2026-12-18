# 3D petal rebuild

This model-only branch replaces the 20 distinct petal models already used by
2n Spatial World, plus 14 separate near-field models. The seven commissioned
map flowers and all non-petal assets are unmodified.

The primary shape and color reference for each model is the corresponding
public Florr icon. The icon defines the silhouette, print and palette, not a
canonical back, side or thickness; those are sculpted interpretations.
Intentional material decisions and exact references are documented by group.
The comparisons use matching old/new lighting, framing and view directions.

- [Asset inventory](inventory.md)
- [Garden foliage and Rose](garden.md) · [before/after](garden-comparison.jpg)
- [Rock, Glass and Pearl](minerals.md) · [before/after](minerals-comparison.jpg)
- [Desert and Ocean](../../scripts/petal-rebuild/desert-ocean/README.md) · [before/after](desert-ocean-review.jpg)
- [Jungle and Hel](../../studies/icon-rebuild-jungle-hell/README.md) · [before/after](../../studies/icon-rebuild-jungle-hell/review/ground.jpg)
- [Measured GLB geometry, texture dimensions and SHA-256](model-metrics.json)
- The original source/model reports remain historical records, not metrics of
  this branch. See the new group QA records for current measurements.

The branch retains the existing scene paths, GLB format and model-viewer
contract. To view a local integrated build, install locked dependencies and
run `npm run build`. To edit the geometry or materials by hand, import the
GLB in Blender. Do not use the old model transport hashes or old optimized
GLB copies when rendering the rebuilt assets.

Latest: [targeted Tomato / Compass / Sand repairs](followup/README.md).
