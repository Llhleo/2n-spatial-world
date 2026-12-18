# December 19 feedback revision

The release manifest is authoritative. Range generators and the range contact
sheets describe the original review snapshot. For editable mesh
authoring there are no hidden downloads in the delivered GLBs; all materials
and textures used by the models are embedded. Do not regenerate over the active
catalog from a historical range workflow; build into scratch and apply the
revised recipes where applicable:

- Four-particle forms #010, #026, #044, #051 and #082 use the
  [coplanar generator](../coparticles/coplanar.py) with original published GLBs
  and the public icons as its source references. The centers share the icon's
  XY plane; each particle retains actual depth.
- Ordinary Bubble #013 and Magic Bubble #091 use the revised Bubble recipes
  in this directory. The spherical soap film is alpha-blended, and its
  reflections wrap without a flat seam. Cyan distinguishes Magic Bubble.
- [Dice #067](067-dice/) is a local-axis cube. Its original-looking front
  uses the manifest's optional camera up vector while looking from +Z.
  Do not also roll the object when using that vector.
- Coral #090 uses [the revised coral recipe](../073-096/revise_coral.py).
  It has a smooth continuous surface; the gaps between the three large
  branches are intentional.
- #103, #104, #116 and #118 are catalog exclusions; they are not erased from
  the official icon numbering or from Git history.

The [rendered comparison](../../review/revisions/Florr-3D-petals-before-after.jpg)
uses the previous and current binaries. The standalone per-group reports in
the review directory contain geometry and material checks. The original
Tomato and rarity variants are unchanged.
