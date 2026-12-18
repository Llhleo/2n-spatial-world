# Garden / official petal study

These four independently edited volumetric GLBs use the official public petal art as **front-view** reference. The artists of florr.io are credited for the original icon designs. The game's authors have not published a 3D source here: volume, normals, material response and back surfaces are the new interpretation. The black/white card lettering was excluded; no alpha-blended billboards, text, or rarity-frame geometry. All objects use a single indexed, manifold surface with physically lit UV texture.

| model | primary source | 3D interpretation |
|---|---|---|
| Clover | https://florr.io/petals/46.svg | Common three separate teardrop blades, connected at the original junction, each with raised green inner region. |
| Leaf | https://florr.io/petals/22.svg | Diagonal point, asymmetric blade, round stem, darker raised midrib, swept S-camber. |
| Golden Leaf | https://florr.io/petals/97.svg | Official variant reuses the Leaf path; the different gold palette and slightly more lustrous surface stay distinct without inventing veins. |
| Rose | https://florr.io/petals/5.svg | The original is a pink circular bead rather than a botanical flower. Dark satin lip and lighter rounded central cap retain the two zones in profile. |

Parsed bytes pinned by SHA-256 in garden_build.py and measurements.json. Baseline 2n Garden GLBs from Llhleo/2n-spatial-world@b2fa143f5f67feca98452cab9c37e8a1761eb8e7. The equivalent companion-display objects have the same face convention and apparent scale. No change to placed environment vegetation, player flowers or original site.

**Build.** From `scripts/petal-rebuild/garden/`, run `python garden_build.py` with Inkscape, Pillow, SciPy, NumPy and contourpy installed; it verifies each reference hash before building. **Visual QA.** cc -O2 -shared -fPIC raster.c -lm -o raster.so; python compare.py. The baseline inputs in old/ must come from the pinned GitHub revision. For interior mark overlap, compile with -DALBEDO_ONLY to raster-albedo.so and run python motifs.py. QA renders use an orthographic camera with unity rotation for the catalog front, +55° yaw/+16° pitch for the angled comparison, and a true edge-on view at +90° yaw. Lighting is fixed and the uniform scene scale is identical for every before/after pair. The front-view overlap is not a statement about official 3D depth. Contours are measured on projected mesh triangles, not on PNG transparency.

**Companion tier.** Run `python garden_build.py --companion` to create higher-detail, separately sampled 1024×1024 triple variants of Clover, Golden Leaf and Rose. They have a denser parametric surface, softly interpolated normals and finer icon border than the 512×512 terrain GLBs; not copies or dummy subdivisions. `python companion_qa.py` checks the actual UV image size, 2× triangle floor and six-view geometric overlap against the new ground GLBs, reporting all actuals in companion_qa.json.
