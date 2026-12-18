# Item contours · Jungle / Hell

The site models are new, unofficial three-dimensional interpretations of the in-game artwork. The referenced SVGs are artwork from Florr.io and are not redistributed here. Three-dimensional depth, rear surfaces and manufacturing profiles are interpretations, not claims about official 3D models.

| Item | Actual icon | What was rebuilt |
|---|---|---|
| Bur | [64](https://florr.io/petals/64.svg) | Rounded perimeter lobes, fluted thickness and a raised central boss, rather than chipped texture highlights. |
| Peas | [44](https://florr.io/petals/44.svg) | Four rounded, slightly overlapping bodies in the original orthogonal cluster; their centers and boundaries come from separate path masks. |
| Tomato | [60](https://florr.io/petals/60.svg) | Tilted, asymmetric fruit and raised green sepals following the upper-left outline. Rear skin is red, not a repeated front decal. |
| Compass | [71, Ultra](https://florr.io/petals/71_6.svg) | Silver bezel, recessed blue dial, raised red/white needle and central pin. The base-rarity icon depicts a broken gray compass and is not the reference for the working one. |
| Dark Mark | [61](https://florr.io/petals/61.svg) | Five points with a crossing pentagram in relief. The SVG fills its central cell and its five tips; these are intentionally not cut out. |
| Corruption | [80](https://florr.io/petals/80.svg) | Rounded cranium, three lower points and three open through-holes (both eyes and nose). The earlier red variant is replaced by opaque smoky graphite: a 3D material interpretation of the icon’s translucent black ink. No alpha sorting or fake black eye decals. |

Only the two duplicated caption paths at the SVG root are discarded when reconstructing the reliefs. For Compass, the source’s round profiles and needle endpoints are used analytically. No stock flower meshes, depth-map billboards, GLB transforms, runtime changes or glow overlays. Camera-facing axes follow the existing companion profiles. Each ground asset and display counterpart has a single indexed triangle primitive, normals, UV0 and embedded PNG albedo. The ground atlas is 512² and display atlas is 1024². The relief meshes have separate fronts/backs with color dilation for mip filtering; the precision-turned compass uses six broad, isolated paint swatches to avoid sampling contamination. Close models are independently sampled and simplified.

## Reproduce and inspect

Use an unmodified checkout of `Llhleo/2n-spatial-world@b2fa143f5f67feca98452cab9c37e8a1761eb8e7` as the baseline. The scripts **do not** use old geometry to create the new surfaces; only each asset's old bounds and center are read. Fetch the input SVGs into the untracked local `source/` directory with the link-and-hash manifest; no SVGs are packaged with this study.

```sh
# Debian: python3-vtk9 python3-numpy python3-scipy python3-pil librsvg2-2 libcairo2 g++
/usr/bin/python3 fetch-references.py
/usr/bin/python3 build.py /path/to/clean-baseline /tmp/new-models
/usr/bin/python3 proof.py /path/to/clean-baseline /tmp/new-models
/usr/bin/python3 audit.py /tmp/new-models
```

The procedural source includes editable relief profiles for each object; contours, internal motifs, relative placement and base coloring come from the SVG paths. Both reports and contact sheets are in `review/`. The old and new meshes in each pair use the same orthographic camera, center, scale, shader and light; a change in thickness therefore remains visible. The frontal silhouette overlap is computed without the caption, after aligning mask bounds, not from a textured card or a cached thumbnail. For Corruption, the reference thumbnail retains its native low opacity; its real negative-space channels are preserved and measured on the actual mesh. Tests are asset-level, not a physical Safari or live-site acceptance test.
