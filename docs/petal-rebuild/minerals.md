# Rock, Glass, Pearl: model construction

These are editable original 3D interpretations of the game icons, not official 3D meshes. No labels, rarity cards, rasterized flat sprites, animation or site components are included in the models.

| Petal | Original graphic (feature only) | Modeled form | Existing authored view |
|---|---|---|---|
| [Rock #3](https://florr.io/petals/3.svg) | Unequal five-sided stone, flat grey fill and dark rim | Rounded stone corners, distinct ink-grey chamfer, tapered offset lower body. No invented cracks or mottled noise. | Garden XZ; upper face +Y, up −Z |
| [Glass #79](https://florr.io/petals/79.svg) | Asymmetrical whitish shard with a translucent face (~49% opacity) and a brighter rounded rim (~70%) | Closed double-beveled shard with actual thickness; embedded RGBA material preserves the clear centre, without adding prism/rainbow decorations. | Garden XY; feature view +Z, up +Y |
| [Pearl #32](https://florr.io/petals/32.svg) | Cream disc, muted outer rim, **one** bright round glint on the upper right | Continuous nacre volume with a rounded back; glint is positioned for the existing companion camera. Separate ground and closer display tessellations. | Companion −Z, up +Y |

**Rebuild offline:** from the branch root, run `python scripts/petal-rebuild/minerals.py --root .`. Requires Python 3, NumPy and Pillow only. Outputs the two Garden GLBs and both Pearl GLBs. The adjustable parameters (projected polygon corners, bevel/rounding profile, depth, paint recipe, tessellation) are in the script. Regular production build, if ever approved, regenerates the existing placement and asset-delivery caches separately.

Source-icon whole-file SHA-256 digests, checked 2026-12-18:

- #3: `b7aa1faf6110286e7f81a92c4bc01b383dde3b972ca215abd40ace09d0fcc7c3`
- #79: `a8f612100e6c457f38d8383f85066816f77bc30d061d70c8a63005e14ef293bd`
- #32: `b351464ba8022ec78dab755fc233575605fef310ccfbd800b0657e9cde655d9f`

### Static verification
[Identical-pose contact sheet](minerals-comparison.jpg). Old/new renders use the same camera basis, scale and lighting for each species. The three-quarter view uses the same 47° turn and slight elevation. The Pearl renders compare companion to companion. Game references omit the text below each icon. An orthographic CPU renderer projects the actual GLB triangle positions, normals, UVs and embedded texture with visibility and alpha; these are not artist paintovers.

Centred, longest-edge-normalised front mask IoU versus the official icon (shape only; does not score color or detail): Rock 0.823 → 0.994, Glass 0.867 → 0.991, Pearl 0.993 → 0.995. The key Pearl improvement is its warm ring and single white highlight, not a claim of large silhouette gain.
