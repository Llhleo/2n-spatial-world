# Sand #26 · selective geometry/normal repair
Source: Llhleo/2n-spatial-world at 18bd811d0608d1ff92a17a01fda0535655e3a433. Two GLBs only. Original source and output texture PNGs match byte for byte. [Florr's #26 icon](https://florr.io/petals/26.svg) is the original reference (SHA-256 ba9ef2a5f6ed2db5818f43fc00541f9741d67a4bf7fadb082bfbef5b940549d0); comparison PNG removes only the caption paths.

**Actual faults vs intended overlap.** Blender BVH and an independent float64 AABB sweep + proper triangle/segment test confirm 5 disjoint-face pairs crossing *inside grains* on the original display variant, across 2 local folded regions. After repair: zero. The four closed solids lightly overlap adjoining grains. Cross-grain pairs stay 558 HD / 410 terrain, including identical counts for each pair of grains, retaining corner contacts and the open center rather than pulling the design apart. Bounds unchanged in all three axes independently in both variants. At 1024², centered front projection still has a connected hole of 8,095 pixels (HD) and 8,070 pixels (terrain). Four connected components after positional welding with Euler characteristic 2 each, closed, manifold, and positive signed volumes. No zero-area faces, inward corner normals, or degenerate UV triangles. Two lit tiers remain 1 mesh/1 material/1 primitive each. No site code, deployment, video, or storage changes.

**Appearance.** Ground geometry had no self-intersections, but real sawtooth shading showed on all four bevels, especially on the back. Viewing with neutral albedo preserves the teeth; holding normals constant removes them. Ground and (more subtle) display variants get independent split normals at the true facet transition, not a new texture. Original gradients are retained where the candidate correction is within 3°. Three small reversed corner-normal fans in the terrain receive sub-0.01%-span vertex repairs; the largest individual display correction is 0.201% of its overall span. On the display, 15 unique spatial vertices move; on terrain, 9. No topology or face-order changes after positional welding. There are extra GPU vertices to encode split normals. PNG hashes, actual displacement, UV edits and exact bounds are in [Edit scope](edit-scope.json).

**Render and test.** [Sand proof](sand-proof.jpg) is the quick comparison. Four 2275 × 2509 before/after sheets show the cluster plus each independently framed grain at five angles (front, two opposing grazing views, edge-on, oblique reverse). A two-sided software rasterizer uses actual GLB positions, indices, interpolated normals, UV and embedded texture; separate Three r180 WebGL / GLTFLoader renders check actual GLB decoding and front-face culling. WebGL runs via Chromium SwiftShader, not a real iPhone. 7,200 terrain, 15,598 display triangles (2.17×), 1024×2048 and 1536×3072 original RGB atlases. Neither a visual change in the official game nor a claim about its original 3D sides/underside. The canonical front comes from Florr's #26 SVG.

To reproduce from the repository root, supply a clean checkout of the pinned
pre-repair model and a separate output directory:

```sh
base=/path/to/clean-pinned-repo
out=/path/to/new-output
s=scripts/petal-rebuild/sand-detail
gcc -O2 -fPIC -shared "$s/raster.c" -o "$s/raster.so" -lm
OPENBLAS_NUM_THREADS=1 python "$s/repair.py" "$base" "$out"
OPENBLAS_NUM_THREADS=1 python "$s/precise.py" "$base" "$out"
blender -b -t 2 --python-exit-code 1 -P "$s/blender_bvh.py" -- "$base" "$out"
```
