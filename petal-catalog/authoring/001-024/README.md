# Petal sculptures · IDs 001–024

One model for **each official unsuffixed icon**. These represent species, not every rarity formation. They do not replace runtime files on the 2n site. Reference designs and names belong to the creators of florr.io. Official lettering is never geometry; backs, volumes and materials are interpretations. Raw SVGs are fetched into the private cache, not redistributed.

Import any GLB in Blender: no splats, alpha-cut planes or external texture files. New meshes use closed section stations: a long-axis shell for rice, wing and feelers; an independently editable component for each berry, seed and feeler; a five-anchor radial sweep for Web. The front color atlas registers to the measured contours and pigment. Displacement, changing thickness, camber and reverse surfaces come from the parameter source. Bubble uses semitransparent closed geometry. Face/reverse surface groups reference the same vertex lattice; weld coincident vertices in importers that split by material.

New models use +Z front and +Y up; report.json gives the orientation for preserved models. GLBs for #3, #5, #7, #11 and #22 come from revision cef6b23dd5759e04311300d4bcad94cdc35ed5b7 of [2n Spatial World](https://github.com/Llhleo/2n-spatial-world/tree/cef6b23dd5759e04311300d4bcad94cdc35ed5b7). They retain their original artist units and topology. For display, center and uniformly scale the entire model, not individual parts.

## Reconstruction
Requires Python (NumPy, SciPy, contourpy and Pillow), librsvg2 and cairo. Use a checkout of the pinned 2n commit for the five unchanged assets; the other nineteen require no original model files.

    python sources/sculpt.py --cache private --out models --baseline /path/to/2n-spatial-world

Individual example: python sources/sculpt.py 8 13 17 20 24 from this directory. The generator verifies the exact source hash. For the preserved five, the original generation sources are in the 2n checkout under scripts/petal-rebuild/ (garden, desert-ocean, minerals.py).

## Three verification passes
1. Independent GLB/PNG decoder and C triangle rasterizer compare the actual orthographic model against a separate render of the source, excluding its final two caption paths. Equal longest-edge framing, no fitted rotation or stretch. Pigment/alpha differences on an 8-bit scale. This checks material pigmentation, isolated from studio lighting.
2. Welded mesh verification checks indices, boundaries, non-manifold edges, degenerate triangles, normals, orientation and thickness. Lit angled, edge-on and reverse views are also visually inspected. The four overlapping but editable berries are intentional, not a boolean union.
3. Chromium with Three.js r180 GLTFLoader decodes all GLBs and their embedded sRGB textures. The renderer generates one unlit comparison and four lit views (front, three-quarter, edge, back). Software WebGL (SwiftShader); not a physical iPhone Safari test.

For verification, create the qa/ and private/ directories, install Three.js r180 into private/three/ (or symlink it there) and install Python Playwright and Chromium. CPU: cc -O2 -shared -fPIC sources/raster.c -lm -o private/raster.so && python sources/check.py. Runtime: CHROME=/path/to/chromium python sources/runqa.py. Contact sheets compare artwork and lit geometry. Do not include private/ when distributing.
