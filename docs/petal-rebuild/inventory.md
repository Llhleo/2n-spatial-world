# 2n spatial-world: verified 3D petal inventory

Base inspected: `b2fa143f5f67feca98452cab9c37e8a1761eb8e7`. Paths below are relative to `public/assets/`. This inventory is scoped to the actual GLB assets of this repository, not to the entire florr.io catalog or an offline film's memory-only renderer.

| Ground models (one GLB per basename) | Basenames | Separate close-up GLBs in `companion-display/` |
|---|---|---|
| `garden-petals/` | clover, glass, goldenleaf, leaf, rock, rose | clover, goldenleaf, rose |
| `desert-petals/` | cactus, iris, pincer, sand, stick | cactus, iris, sand |
| `ocean-petals/` | pearl, shell, starfish | pearl, shell, starfish |
| `jungle-petals/` | bur, compass, peas, tomato | compass, peas, tomato |
| `hell-petals/` | corruption, darkmark | corruption, darkmark |

**20 distinct petal species, 34 petal GLBs.** Seven other GLBs, `map-flowers/01.glb` … `07.glb`, are user-created map flowers, not seven additional Florr petal types. Those are excluded, as are Garden study scenery (rock face/rock moss/fern glTFs), scene code, procedural decoration and any video work.

### How the site consumes them

- `src/garden-assembly.js` specifies the six names and placement planes; `src/biomes.js` connects it to the world. `src/desert-production.js`, `ocean-production.js`, `jungle-production.js` and `hell-production.js` specify those regions' catalog paths. Golden Leaf is also used in Desert/Jungle, Rock in Jungle, and Desert Sand on the coast. Each reuses its original GLB; these are not new species.
- `src/petal-loader.js` selects the first mesh. The instance code generally consumes that mesh's geometry and material directly; extra nodes or whole-file adapters can disappear. The original GLBs have no required Draco decoding extension. Editable source models should export one mesh, one primitive with indices, normals and UVs, an embedded color texture, and no node rotation/scale that changes the silhouette. `scripts/petal-geometry.mjs` reads uncompressed float32 positions for placement.
- `src/road-traffic.js` and `src/lookback.js` list the featured close-ups; `src/petal-fronts.js` specifies their signed front/up vectors. Compare silhouettes using each species' own view, not one shared world-Z view for all species.
- `npm run build` executes `scripts/bake-petal-placement.mjs` then `scripts/build-model-transport.mjs` before bundling. Those scripts regenerate the geometry signatures, compressed asset hashes and mirror descriptors; a stale transport manifest does not represent new GLBs.
