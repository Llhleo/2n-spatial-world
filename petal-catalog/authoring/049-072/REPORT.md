# 049–072 / verification ledger

24 species represented; 23 pass all three gates. The retained original Tomato is an explicit exception, not a pass.

| ID | Species | Front IoU | RGB MAE / 255 | Depth/front span | Triangles | Open / nonmanifold edges | WebGL2 views | Status |
|---:|---|---:|---:|---:|---:|---:|---:|---|
|49|[Basil](https://florr.io/petals/49.svg)|0.9942|0.38|0.282|6,198|0 / 0|4|verified|
|50|[Orange](https://florr.io/petals/50.svg)|0.9927|0.92|0.691|6,164|0 / 0|4|verified|
|51|[Ant Egg](https://florr.io/petals/51.svg)|0.9963|0.68|0.784|6,198|0 / 0|4|verified|
|52|[Poo](https://florr.io/petals/52.svg)|0.9935|0.20|0.653|6,182|0 / 0|4|verified|
|53|[Relic](https://florr.io/petals/53.svg)|0.9927|0.41|0.434|6,200|0 / 0|4|verified|
|54|[Lotus](https://florr.io/petals/54.svg)|0.9918|0.62|0.398|6,194|0 / 0|4|verified|
|55|[Light Bulb](https://florr.io/petals/55.svg)|0.9943|0.82|0.655|6,194|0 / 0|4|verified|
|56|[Cotton](https://florr.io/petals/56.svg)|0.9914|0.68|0.763|6,196|0 / 0|4|verified|
|57|[Carrot](https://florr.io/petals/57.svg)|0.9892|0.66|0.423|6,196|0 / 0|4|verified|
|58|[Bone](https://florr.io/petals/58.svg)|0.9864|1.06|0.523|6,200|0 / 0|4|verified|
|59|[Plank](https://florr.io/petals/59.svg)|0.9916|0.59|0.269|6,192|0 / 0|4|verified|
|60|[Tomato](https://florr.io/petals/60.svg)|0.9253|29.11|0.793|32,000|16898 / 0|4|approved legacy exception; deliberately unchanged|
|61|[Dark Mark](https://florr.io/petals/61.svg)|0.9856|0.38|0.152|6,198|0 / 0|4|verified|
|62|[Rubber](https://florr.io/petals/62.svg)|0.9924|0.70|0.377|6,200|0 / 0|4|verified|
|63|[Blood Stinger](https://florr.io/petals/63.svg)|0.9847|0.24|0.550|6,196|0 / 0|4|verified|
|64|[Bur](https://florr.io/petals/64.svg)|0.9892|0.18|0.538|6,180|0 / 0|4|verified|
|65|[Root](https://florr.io/petals/65.svg)|0.9797|0.52|0.375|6,198|0 / 0|4|verified|
|66|[Ankh](https://florr.io/petals/66.svg)|0.9904|0.45|0.373|6,192|0 / 0|4|verified|
|67|[Dice](https://florr.io/petals/67.svg)|0.9946|1.56|0.740|6,200|0 / 0|4|verified|
|68|[Talisman of Evasion](https://florr.io/petals/68.svg)|0.9852|0.98|0.297|6,198|0 / 0|4|verified|
|69|[Battery](https://florr.io/petals/69.svg)|0.9881|0.56|0.549|6,200|0 / 0|4|verified|
|70|[Amulet](https://florr.io/petals/70.svg)|0.9954|0.81|0.398|6,200|0 / 0|4|verified|
|71|[Compass](https://florr.io/petals/71_6.svg)|0.9864|1.61|0.409|10,640|0 / 0|4|verified|
|72|[Disc](https://florr.io/petals/72.svg)|0.9933|0.04|0.095|14,592|0 / 0|4|verified|

All 4 views are rendered by a native Chromium software WebGL2 context with Three.js r180 GLTFLoader, not simulated projections. See README for the exact metric, coloring, alignment and eligibility rules. The retained Tomato is the deliberately unchanged original visual; it renders, but the art does not exactly match the official numeric icon and its mesh is open. Exact grounds and numeric measurements are in manifest.json.

## Individual modeling notes

- **49 Basil** (Basil): Three keeled basil blades in three directions with cupped laminae, rolled edges and raised midribs; adapted from Golden Leaf profile language.
- **50 Orange** (Orange): Three round citrus bodies overlapping at different depths with three curled green leaves nestled against their peel.
- **51 Ant Egg** (Egg): Four complete rounded egg bodies assembled as a staggered clutch, not a four-lobed stamped plate.
- **52 Poo** (Poo): Three stacked asymmetric coils: heavy bottom cushion, pinched middle and twisted tapered peak.
- **53 Relic** (Relic): Four-point convex gold lens, opposed tent facets and thick center boss tapering into drawn horns.
- **54 Lotus** (Lotus): Eight curled petal tips on an undulating rosette; raised center seed boss and a cupped calyx below.
- **55 Light Bulb** (Bulb): Bulging lamp envelope with narrowing neck, raised filament, threaded metal base.
- **56 Cotton** (Cotton): A round cotton boll with undulating lobes, shallow fibre clefts and asymmetric rear tufts.
- **57 Carrot** (Carrot): Radially tapering carrot body with fine transverse growth ridges and an independent folded green crown.
- **58 Bone** (Bone): Curved bone shaft, deeply rounded twin condyles on both ends with a recessed rear marrow groove.
- **59 Plank** (Plank): Beveled hewn lumber with an incised face knot, sawn edges and a rippled reverse wood grain.
- **60 Tomato** (Tomato): Approved original repaired tomato with intact flesh, calyx and UVs.
- **61 Dark Mark** (Mark): Five-point crossed sigil with raised casting lines over a sloping five-point gem and tapered ends.
- **62 Rubber** (Rubber): Flexed eraser block; a heavily rounded rubber shoulder with dipped back, separate face and edge rolls.
- **63 Blood Stinger** (Stinger): Asymmetric triangular sting with a lengthwise cutting arris, pointed tip and fluted thick heel.
- **64 Bur** (Bur): Round hooked burr seedpod with a domed central kernel and radially repeated barbs in two depth bands.
- **65 Root** (Root): Crooked root with a thick cut foot, tapering shoot and longitudinal corkscrew bark flutes.
- **66 Ankh** (Ankh): Cast ankh with raised shoulder, flared terminal and elliptical recessed eye under a bronze arch.
- **67 Dice** (Dice): Rounded six-faced die: five inset front pips, two on the back and 1, 3, 4 and 6 inset on other faces.
- **68 Talisman of Evasion** (Talisman): Three swept gold blades with lifted leading edges and a green cabochon boss over a rear socket.
- **69 Battery** (Battery): Cylindrical battery casing, copper shoulder and protruding silver contact. Colored bands wrap around its circumference.
- **70 Amulet** (Amulet): Hexagonal gem in a stepped faceted setting with a raised polygonal table, bevels and pointed pavilion.
- **71 Compass** (Compass): Approved two-sided compass: continuous turned case, raised dial, faceted needles and pivot on both faces.
- **72 Disc** (Disc): A genuinely perforated guard ring with a crowned outer lip, inner rounded edge and turned underside groove.
