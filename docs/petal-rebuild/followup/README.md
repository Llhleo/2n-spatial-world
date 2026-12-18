# Targeted petal repairs

This follow-up changes only these six models. The finished video and the
production branch are not part of this change.

- **Tomato:** uses the original `b2fa143` meshes, not the sculpt from
  `18bd811`. All triangle corners retain their original positions and
  normals, and both triangle counts are unchanged. Retouched the existing
  red/green atlas; split UV corners only for the 18 terrain and 1,804
  close-up triangles whose original three UVs all sampled one texel. The
  embedded PNG is editable in Blender. Both GLBs request double-sided
  material rendering, revealing some original reverse-wound surfaces rather
  than moving or replacing them. Placement and companion rendering honor
  this; a separate road-story material forces FrontSide and was not changed.
  A few old mesh seams and green/red marks remain at magnification.
  [Original mesh comparison](tomato-comparison.jpg) ·
  [Final terrain views](tomato-terrain-final.jpg) ·
  [Final close-up views](tomato-display-final.jpg).
- **Compass:** both sides have readable blue dials, sculpted red-white
  needles and axis caps. Face scale and the old front convention stay in
  place. In the reproduced phone-sized Jungle frame, the same placement
  that used to render a gray back now shows the dial.
  [Face and real-placement comparison](compass-proof.jpg).
- **Sand:** corrected five within-grain crossing pairs in the close-up
  mesh; isolated terrain bevel normals to remove sawtooth shading. Each
  of the four grains still has the original texture, edge contacts and
  shared central gap. [Enlarged comparison](sand-proof.jpg) ·
  [Audit and reproduction](sand-detail.md).
