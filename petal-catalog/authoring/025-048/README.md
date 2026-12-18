# Florr catalog 025–048 | mesh studies

These are fan reconstructions, not official 3D assets. Each URL in the report is the **unsuffixed** official card for that catalog ID. The final two caption paths are excluded, including their black outlines. All other paths and clip groups are retained. Only the input URLs and their hashes travel with this source; input SVGs are downloaded into a local cache.

New models use +Z viewing axis and +Y up. Object sizes of inherited display assets differ: normalize each bounding box for a gallery. Eight named world assets are byte-for-byte copies from Llhleo/2n-spatial-world at the revision in sculpt.py, with their original units and axes. In particular Sand is the already repaired four-grain version. See the per-item front/up vectors.

## Reproduction
From the range folder (sibling directories sources/, models/, evidence/):
1. System libraries: cairo, librsvg-2, libgobject, C compiler, Chromium supporting WebGL/SwiftShader. Python: NumPy, SciPy, Pillow, Playwright. For GPU tests, install three@0.180.0 or provide THREE_DIR pointing to that package.
2. Run `python sources/reference.py`. Every SVG is checked against `sources/pins.json`. This creates captionless transparent raster references in cache/.
3. Run `python sources/sculpt.py` to regenerate missing inherited GLBs and all new studies. No files outside this range are touched.
4. `cc -O2 -shared -fPIC sources/qa_raster.c -lm -o cache/qa_raster.so` then `python sources/inspect_export.py`.
5. `CHROMIUM=/path/to/chromium THREE_DIR=/path/to/three python sources/gpu.py`; repeat with `--macro` to render a 1.9× reverse three-quarter inspection. `python sources/contact.py` assembles full-object sheets; `python sources/reports.py` collects reports.

## Distinct checks and limits
- **Signature face:** separate barycentric CPU rasterizer decodes exported indices, normalized UVs, PNG image and opacity from GLB, then compares an orthographic, unlit render with captionless official art. Same longest edge; no nonuniform scaling or angle fit. Reports list silhouette overlap, RGB and alpha errors. PBR-lit screenshots are not color calibration targets.
- **Geometry:** read the binary afresh, weld coincident UV seams, count triangle/vertex incidence, degenerate faces, shell components, depth levels/ratio and signed volume. Oblique, edge and reverse snapshots document uncalibrated portions of each object. #48 is explicitly an open atmospheric effect with intentional zero frontal coverage, not a closed prop.
- **Runtime:** native Three r180 GLTFLoader, MeshStandardMaterial, WebGL2/SwiftShader, embedded texture dimensions, upload handle and successful readPixels from four fixed cameras. An additional high-magnification reverse check is separate from orthographic shape validation. This is not a physical iPhone Safari certification.
- Radial cut edges are used for Lightning and the Cutter bore; dedicated closed shells for Dahlia. Jelly matches nonopaque original paint. #48 has only label paths in the original. Without an elevated camera it is intentionally invisible. The optional side-only stylization is not presented as official art. #46 is the three-leaf base and not a substitute for the official four/five/six-leaf alternate drawings.

The source panels and sculpt recipes for backs, pores, hilum, venation, material and depth are art direction. They are not evidence of official backside views. Attribution: original Florr.io item art via the item URL; existing world models from the pinned 2n repository. qa_raster.c reuses the independent 2n petal-audit CPU rasterizer, separate from this exporter.
