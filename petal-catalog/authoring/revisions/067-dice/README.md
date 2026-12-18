# 067 Dice, cube revision

This generator replaces the legacy id 67 recipe in the range atelier. It makes one watertight, intrinsically axis-aligned cube. Its three principal dimensions are equal, rather than matching the square's *rolled* screen bounding box in depth. The grey shoulders curve smoothly into a true planar face. All twenty-one circular wells are modeled and shaded on the six actual surfaces. Nothing is projected from the front to fake the other five faces.

Build with Python 3, NumPy and SciPy:

    python3 build_dice.py /path/to/067-dice.glb

The native up axis is +Y, forward +Z. To reproduce the reference roll, put the camera along +Z looking at the origin with up = (0.6216169548336679, 0.7833213653816151, 0), a +38.434309° visually counterclockwise roll of the picture. Do not rotate the GLB. Face counts +Z/-Z/+X/-X/+Y/-Y: 5/2/1/6/4/3.

Optional independent proof: use a scratch directory containing the generated file, the verified official reference icon saved as ref.svg, and the former catalog GLB as input/petal-catalog/models/067-dice.glb. Run Blender 4.3+ and the checker (NumPy, SciPy, Pillow, Inkscape) at these paths:

    blender -b -t 3 -P render_dice.py -- /path/to/scratch
    python3 check_dice.py /path/to/scratch

The eight shaded shots are noninteractive actual Cycles imports. The separate unlit front color comparison uses the triangle bytes and untouched official graphic with the text label removed. The SVG and its raster intermediate are not redistributed in the source package.
