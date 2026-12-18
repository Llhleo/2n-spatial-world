# Florr 3D petal catalog

A model-only collection. The goal is an editable mesh for each in-scope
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

## Inventory and contact sheets

- **116 in-scope base species:** 115 passed all three new-model checks. The
  user's original repaired Tomato is the one retained exception; its original
  geometry cannot be certified watertight. It is available separately under
  [retained/](retained/) and not included in the 115.
- **Removed from active 3D inventory:** Bandage (#103), Pharaoh’s Crown (#104),
  Paranormal Goggles (#116), and Champion’s Crown (#118). Their official IDs
  are still documented in the manifest; this does not change any in-game item.
- **Two additional distinct rarity sculpts:** [Unique Mjölnir](variants/094-unique-mjolnir.glb)
  and [three-fragment Eternal/Unique Soul Splitter](variants/115_8-soul-splitter-eternal.glb).
  These do not constitute an exhaustive rarity variant sweep across all IDs.
- [Verified models](models/) · [Complete manifest and evidence summaries](manifest.json)
  · [Editable generators](authoring/) · [Historical batch visual checks and reports](review/)
- Spotlight: [Fossil](models/119-fossil.glb), [Crystal Shard](models/120-crystal-shard.glb),
  [Golden Leaf](models/097-golden-leaf.glb).
- [Air](models/048-air.glb) intentionally has no visible front, as the official
  SVG has no object beneath its label; oblique airflow ribbons are an
  interpretation, not an official outline.

Existing batch sheets are snapshots from the original review, and can include
superseded models or excluded IDs. Active models are listed only by the manifest.
See [the December 19 revisions and current contact sheet](authoring/revisions/README.md).

To verify the catalog's claims are attached to the exact delivered binaries,
run `python3 petal-catalog/tools/validate_assets.py` from the repository root.
