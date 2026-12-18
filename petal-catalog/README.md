# Florr 3D petal catalog

A model-only collection. The goal is an editable mesh for each verified
petal species appearing in the official catalog, not one model per identical
rarity colorway. A rarity-specific shape is identified explicitly when used.
The collection does not replace the 2n site's scene models, change the
video, or claim to contain an official three-dimensional model.

The existing 2n designs are the finish and style reference. Leaf-shaped
models use the established Golden Leaf as a reference for the swept blade,
three-dimensional lip and raised vein. Existing approved meshes may be
retained, not silently redesigned. New models need shaped depth and
intentional sides and backs, not a uniform extrusion or a Gaussian splat.

## Three checks per accepted model

1. **Original reference:** compare the best matching 3D face to the actual
   official public SVG, aligning view and uniform scale. Check identifying
   paint, motif, outline and variant. Two-dimensional reference does not
   establish an official back or a true depth. Invisible or translucent
   references must be described, not scored with a fabricated silhouette.
2. **Form and geometry:** inspect enlarged front, three-quarter, profile and
   back. Verify real volume, sense of thickness, reviewed components,
   material transitions and unresolved defects. No unexplained open seams,
   non-manifold groups, flipped normals, or unwanted intersections.
3. **Export and render:** render the saved GLB via Three.js GLTFLoader from
   multiple sides and check atlas orientation, complete coverage, depth and
   material behavior. Report any intended transparency and limitations.
   Record the approved asset hash, positive evidence and official icon URL.

Only measured passes are saved in `models/` and counted as published.
`manifest.json` is the source of truth for added models. Numbered files
refer to public icon IDs, which are distinct from server entity and combat
enum indices. GLBs are editable with ordinary glTF tools and Blender. Raw
official SVG files are not bundled; record their public URL and SHA-256.
