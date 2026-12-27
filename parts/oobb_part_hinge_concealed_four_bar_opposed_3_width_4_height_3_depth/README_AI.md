<!-- oomp:readme:start -->
# FoldFlat 90 · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth`

Input | Value
---|---
`width` | `3`
`height` | `4`
`depth` | `3`
`joins_components` | `True`
`cut_stock` | `False`
`print_project.supports` | `True`
`print_project.notes` | `No pause. Remove support from the fork slots and clear the nut pockets before inserting the four pivot nuts.`
`print_project.filament_preset` | `PLA`
`hinge.credit.creator` | `Cuplcompg`
`hinge.credit.profile` | `https://www.printables.com/@Cuplcompg`
`hinge.credit.project` | `ClearSwing 90 – Concealed Multi-Link Hinge`
`hinge.credit.page` | `https://www.printables.com/model/1908262-clearswing-90-concealed-multi-link-hinge`
`hinge.credit.guide_author` | `ClearSwing 3D`
`hinge.assembly_book.subtitle` | `Opposed four-bar / 90 degrees / 3 x 4 OOBB`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = ['3dpr.scad', 'part_1/3dpr.scad', 'part_2/3dpr.scad', 'part_3/3dpr.scad', 'part_4/3dpr.scad']
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

After editing the definition, run this in the project Python environment. A selected build can also refresh shared outputs.

~~~python
from action_make_all import main
main(filter='oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth')
~~~

**Check the result** — Run the travel and interference checks for this linkage. Confirm both end stops, the pivot labels and screw access on a dry assembly.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 4 indexed pieces](part_1/)
<!-- workshop:end -->

Part ID `oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/working.yaml) · [Generated record](working.yaml)

## Design credit

**Inspiration** · [ClearSwing 90 – Concealed Multi-Link Hinge](https://www.printables.com/model/1908262-clearswing-90-concealed-multi-link-hinge) by Cuplcompg on Printables. The original assembly guide credits ClearSwing 3D. ClearSwing 90 inspired the original six-bar project in this collection. FoldFlat uses a separate four-bar mechanism with opposing mounting plates. Its dimensions do not come from the ClearSwing files.

See `hinge.credit.attribution_evidence` in the source definition for the credit check.

## Printed pieces

[Piece index](pieces.json) · [P1S plate record](p1s/plates.yaml)

Keep each index tied to its named export. Run `python working_3mf.py --slice` after the hinge build, then rebuild the assembly guides. Verify the material, supports and nut clearances on a test print.

## Installation render

Open **FoldFlat 90** at 72° in the [Blender file](../../presentation/hinges.blend). An open 12 mm panel in front of a fixed birch backing. Dimensions in mm and angle in degrees. Illustrative installation only.

Run `python working_lifestyle.py` after generating the meshes. Then run `python action_generate_readmes.py`.

## Assembly book

[Manifest](assembly/assembly_manifest.json) · [Quantities](assembly/parts.csv) · [Page checks](assembly/validation.json) · [Contact sheet](assembly/contact_sheet.png) · [Editable assembly](assembly/render/raw/working.blend)

Edit `hinge.assembly_book` in the source definition. Repopulate and run `python working_assembly.py` after the meshes and thumbnails are current. Refresh these pages with `python action_generate_readmes.py`.

## Opposed four-bar

The approved FoldFlat 90 side-view study defines the four pivot centres and nominal plate limits. The general four-bar hood hinge reference illustrates a similar two-link topology. Dimensions here were developed for OOBB independently.

[Original motion study](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/concepts/fold_flat_90.svg) · [Four-bar reference](https://patents.google.com/patent/JP2004161076A/en)

All lengths in mm and angles in degrees. Look down the pivot axes. X runs along the 44 mm backing plate, Y points towards the door and Z along the 59 mm height. A and B are measured from the left edge of the backing at its mating surface. F and G are local to the moving surface with origin at (0,25) when closed. The moving plate spans X=2.5 to 43.5 when closed. Grid centres on each face are U=-15,0,15 and V=-22.5,-7.5,7.5,22.5 relative to the plate centre. M3 candidates use the intermediate 7.5 mm lattice. Omit roots and stop lands. Exact populated holes are recorded in fit_check.json. Stops are tangent to the AF link at A when closed and F when open, over the given local X ranges. Extend each stop 0.3 mm into the fork cheeks for a solid union. Flush abutment altered a corner in the mesh conversion.

The 44 × 59 mm backing has 10 M6 and 15 countersunk M3 positions. The 41 × 59 mm moving plate has 10 M6 and 17 countersunk M3 positions. Both use R7 corners, a 1.5 mm exposed edge round and square mating edges. Local U runs right. Looking down on the print bed, local V runs up. The fixed plate mounts with increasing V towards negative assembly Z. AF centres are 27.54088 mm apart and BG centres are 19.72942 mm apart. The link centres are 6 mm either side of the axial midplane, with 4.2 mm arms in 4.6 mm slots. Each fork has a 5.8 mm locking ear and a 3 mm guide. The 30° nut orientation puts a flat toward the narrow outer wall at G. The 181-pose STL sweep places moving plastic between X=0.969 and 43.550 mm, with 0.9 mm axial separation from the Ø15 corner cylinders. Independent 0.01 degree panel sampling gives 0.280 mm minimum at about 8.6 degrees on the hinge side. A 1.75 mm side gap would raise it to 0.780 mm.

A 360 × 12 mm door overhangs the fixed plate by 4 mm at the hinge edge. The example has 1.25 mm free on either side. The 25 mm separation is measured between the two mounting surfaces with 19 mm clear between plate faces. Ø15 tool cylinders extend 15 mm inwards from each face. The opposite plate limits driver access. No load rating. Print accuracy, stiffness, wear, stop strength, hardware fit and installation tolerances need physical validation.

[Fit report](fit_check.json)

Run `python action_make_all.py` and `python tests/test_fold.py` from the project root. The SCAD test shows interference in red. The travel stops are checked by driving the geometry one degree beyond each limit.

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
