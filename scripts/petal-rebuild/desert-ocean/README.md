# Desert / Ocean: sculpted petal studies

Input: public, first-party gameplay item SVGs, fetched 2026-12-18. The final black-stroke/white-fill path pair is the inventory **name label**, excluded from the reconstruction. The artwork is used as a measured profile for resculpting, not a billboard. The petal and mob namespaces are different: do not use Cactus mob 2, Shell mob 28 or Starfish mob 29 for these items.

| Petal | Source | Features translated to geometry |
|---|---|---|
| Cactus | https://florr.io/petals/11.svg | Eight points with concave spans, radial ridges and one raised central pad. |
| Sand | https://florr.io/petals/26.svg | Four alternating hexagonal grains; central hole, individually beveled bodies, slight depth stagger. |
| Mysterious Stick | https://florr.io/petals/45.svg | The two unequal branches form an angled Y, with a rounded knuckle and a continuous wood-colored skin. |
| Pincer | https://florr.io/petals/27.svg | A single charcoal hooked jaw, not a pair of crab claws; the two tips thin towards the boundary. |
| Iris | https://florr.io/petals/7.svg | Purple orb with an inset-color central disc, sculpted as a swollen lens, not a flower with leaf-shaped petals. |
| Starfish | https://florr.io/petals/31.svg | Single tapered arm with three raised spots in graduated sizes; deliberately not the five-armed mob. |
| Shell | https://florr.io/petals/36.svg | Asymmetric fan with four modeled radial grooves and an uncluttered convex underside. |

The source models are the corresponding paths at [2n-spatial-world b2fa143](https://github.com/Llhleo/2n-spatial-world/tree/b2fa143f5f67feca98452cab9c37e8a1761eb8e7/public/assets). Ground slots: five Desert and two Ocean; five corresponding companion slots, with the original in-plane scale retained independently for each. Native feature face is -Z for Cactus, Sand, Iris and Shell; +Z for Starfish, Mysterious Stick and Pincer. Local up +Y. The rest of the site, terrain, mobs and Pearl are out of scope.

## Rebuild (without altering the original repo)
First fetch and verify the official inputs with `python fetch_references.py` (or set `FLORR_PETAL_REFERENCES` to an external cache containing the verified SVGs). Raw SVGs are deliberately not included. Then run `python build.py PATH_TO_UNMODIFIED_SOURCE_REPO OUTPUT_DIRECTORY`. Dependencies: Python 3, NumPy, SciPy, Pillow, VTK, system librsvg and cairo. Source SVG hashes are embedded in glTF metadata together with the hash of the replaced input. Each GLB has one opaque mesh, one primitive, normals, UV0 and one embedded base-color map; the front and the underside are separate charts. The portion to publish for a models-only delivery is **only** the GLBs under OUTPUT_DIRECTORY/public/assets/. The source, preview and QA are optional review materials, not deployment files.

QA uses the decoded mesh and actual embedded texture, CPU z-buffer/back-face culling, frontal, 49-degree, side and reverse angles. Front IoU is against the official artwork after centering and fitting its longer axis; it is not a claim about the correctness of arbitrary 3D depth in a 2D game. Unlit RGB error is normalized 0–1 on the mask intersection. Edge pairing is evaluated on welded positions (to account for UV seams). There is no WebGL or physical-device performance claim. These new assets have different geometry signatures from the old main-site models; an optional future site rollout should regenerate baked placement/transport rather than treating this isolated pack as a drop-in deployment.

The companion meshes are rebuilt directly from the reference fields rather than subdividing a finished low-detail GLB. Their 174-sample sculpt field retains about 11,000 triangles (15,600 across the four Sand grains); the terrain set uses 156 samples and 5,000 / 7,200 triangles. The companion color comes from a fresh tight-cropped vector rasterization of each reference directly at chart resolution.
