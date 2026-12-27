<!-- oomp:readme:start -->
# Six-bar corner mount · AI notes

<!-- workshop:start -->
## Recreate this design

[Design](README.md) · [Edit inputs](../../config/part_details/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/working.yaml) · [Resolved record](working.yaml) · [Populated record](../../parts_source/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/working.yaml) · [Project workflow](../../README_AI.md)

Full ID `oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth`

Input | Value
---|---
`width` | `3`
`height` | `4`
`depth` | `3`
`variant` | `Eight-piece 3×4 OOBB hinge prototype with seven M3 screw pivots and four beam clamps. Dry-fit hardware before loading.`
`joins_components` | `True`
`cut_stock` | `False`
`print_project.supports` | `False`
`print_project.filament_preset` | `PLA`
`hinge.credit.creator` | `Cuplcompg`
`hinge.credit.profile` | `https://www.printables.com/@Cuplcompg`
`hinge.credit.project` | `ClearSwing 90 – Concealed Multi-Link Hinge`
`hinge.credit.page` | `https://www.printables.com/model/1908262-clearswing-90-concealed-multi-link-hinge`
`hinge.credit.guide_author` | `ClearSwing 3D`
`hinge.assembly_book.subtitle` | `Corner mount / 90 degrees / 3 x 4 OOBB`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = [
    '3dpr.scad',
    'part_1/3dpr.scad',
    'part_2/3dpr.scad',
    'part_3/3dpr.scad',
    'part_4/3dpr.scad',
    'part_5/3dpr.scad',
    'part_6/3dpr.scad',
    'part_7/3dpr.scad',
    'part_8/3dpr.scad',
]
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

After editing the definition, run this in the project Python environment. A selected build can also refresh shared outputs.

~~~python
from action_make_all import main
main(filter='oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth')
~~~

**Check the result** — Run the travel and interference checks for this linkage. Confirm both end stops, the pivot labels and screw access on a dry assembly.

[Layout SCAD](3dpr.scad) · [Layout STL](3dpr.stl) · [Printer project](working.3mf) · [Plate assignments](plates.yaml) · [Assembly PDF](assembly/assembly_instructions.pdf) · [First of 8 indexed pieces](part_1/)
<!-- workshop:end -->

Part ID `oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth`

[Part overview](README.md) · [Project workflow](../../README_AI.md)

Edit the [source definition](../../config/part_details/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/working.yaml). Preserve taxonomy, evidence and unrelated fields.

[Populated record](../../parts_source/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/working.yaml) · [Generated record](working.yaml)

## Design credit

**Inspiration** · [ClearSwing 90 – Concealed Multi-Link Hinge](https://www.printables.com/model/1908262-clearswing-90-concealed-multi-link-hinge) by Cuplcompg on Printables. The original assembly guide credits ClearSwing 3D. The six-bar design adapts the seven-pivot motion from ClearSwing 90. The original guide and Light, Middle and Hard 3MF files informed our measurements. The OOBB plates, split links, screw seats and nut recesses are new.

See `hinge.credit.attribution_evidence` in the source definition for the credit check.

## Printed pieces

[Piece index](pieces.json) · [P1S plate record](p1s/plates.yaml)

Keep each index tied to its named export. Run `python working_3mf.py --slice` after the hinge build, then rebuild the assembly guides. Verify the material, supports and nut clearances on a test print.

## Installation render

Open **Six-bar corner mount** at 54° in the [Blender file](../../presentation/hinges.blend). An open birch plywood cabinet with a 12 mm door. Dimensions in mm and angle in degrees. Illustrative installation only.

Run `python working_lifestyle.py` after generating the meshes. Then run `python action_generate_readmes.py`.

## Assembly book

[Manifest](assembly/assembly_manifest.json) · [Quantities](assembly/parts.csv) · [Page checks](assembly/validation.json) · [Contact sheet](assembly/contact_sheet.png) · [Editable assembly](assembly/render/raw/working.blend)

Edit `hinge.assembly_book` in the source definition. Repopulate and run `python working_assembly.py` after the meshes and thumbnails are current. Refresh these pages with `python action_generate_readmes.py`.

## Motion study

A/B lock to the 8 mm upper ear with a recessed nut on its underside. The shaft enters the 5.4 mm lower guide by 4.4 mm. Tighten each pair of arm halves against the two integral Ø6.4 × 7.2 mm printed spacers on its lower half. E and C have negative insets extending past the inner pivots. From E along EF the clamp is at (-8.4,0). From C along CD it is at (-8.34,+1.02). The plate-side clamps lie on side tabs at (-6.34,+5.5) from F along EF and (-7.12,+4.45) from G along DG. Positive transverse offsets point left in local XY coordinates. The webs take independent midpoint offsets along the same normals, including -1.85 on DE, +5.8 on DG and +4.5 on EF. All three beam layers are 6.8 mm thick. The 7.2 mm spacers leave the centre links and FG tabs 0.4 mm total axial play. There is 0.8 mm at the frame fork. All rotating holes have 0.6 mm nominal diametral clearance.

ClearSwing 90 assembly guide p.2 establishes adjacency and the folding branch. Source X,Z sections cut normal to Y with Bambu source offsets restored are separate part coordinates, independent of assembly placement. Circle centres from polygon bounds, rounded to 0.0001 mm. Useful extraction precision is about 0.01 mm. Manufacturing tolerance remains unknown.

The measured ClearSwing arm centres give the target motion. With the comparison offsets above, the reference closes to 1.768 mm. Its G pivot moves 5.786 mm away from the frame over the first 10 degrees. The OOBB version moves 5.558 mm. Aligning G at 0 degrees, maximum displacement difference is 1.211 mm through the 181 sampled angles. Retain AB and FG exactly and use revised link lengths and turns to clear the M3 clamps. The 45 mm separation between corner rows leaves 30 mm after allowing for the Ø15 access cylinders. The centred 20.8 mm stack leaves 4.6 mm each side. The upper frame ear extends to +11.8 mm and leaves 3.2 mm. Equal 6.8 mm layers retain the previous plate patterns. On the door plate there is 0.85 mm from the 6.8 mm tab root to a Ø6.5 bore at V=±7.5 mm. A trial with 8.6 mm layers and 25 mm screws lost four M6 positions on FG and three M3 positions on AB at the 0.8 mm web limit. The lab starts closed. CAD inspection and the assembly render start at 45 degrees.

Frame and door offsets run from pin axes to mounting surfaces. Edge runs from G along FG to the panel end. Frame is a half-plane. Panel gap is the minimum horizontal separation across sampled angles. Excludes opposite jamb, tool access, print errors, stops and flex. No load rating. The printed set follows compact. Only the reference presets use mesh outlines.

## Prototype

Populate declares one hinge and eight physical pieces. working_scad builds production solids with OOBB primitives. All M3 pockets have overhang enabled, with two 0.3 mm bridge steps per face. EF and CDG each have a top countersunk cheek and a separate bottom nut cheek. AC and BDE run between them.

Both 44 × 59 mm plates have 7 mm plan corner radii, a 1.5 mm exposed edge radius and a square edge on the flat cabinet or door face. These values follow the shared OOBB plate convention. U along A to B or F to G, V along the pivot screw axes. Frame pivots A and B lie at U=-4.2842,+14.5. Door pivots F and G lie at U=-3.1696,+14.5. Both plates have 7.5 mm end inset and a free M6 column at U=-15. Mounting pitch remains 15 mm independent of pivot spacing. Each lug runs at full width from the plate to a semicircular nose. The frame lugs are 8.6 mm wide and the door lugs are 7 mm wide. Frame AB has 8 M6 and 18 M3 holes. Door FG has 12 M6 and 20 M3. Omit positions with less than 0.8 mm web to the roots. Countersink just the four outer-row M3 positions on each exposed face, at U=±7.5 and V=±22.5. All other M3 plate holes remain straight. Neighbouring M3 and M6 holes are alternatives where screw heads compete. Reserve a full Ø15 cylinder at each corner normal to the exposed face, through the moving assembly. These are tool spaces, not counterbores. Show a 15 mm segment in the clearance view. The physical M6 nut proxies use 10 mm flats and are 5 mm thick. The separate side row allowance uses the 10.25 AF by 5.5 deep OOBB M6 printed nut envelope.

The moving stack is 20.8 mm. Nominal screw tip recess is 0.8 mm in the paired arms and 1 mm in the frame guides. Check seating, wear from the threaded shafts, print tolerance, clamp torque and load capacity on a prototype. Defer the tighter 3×3 version. The eight prints occupy 55.876 × 57.470 mm in plan at 0 degrees. This reduces the previous rectangular area by 8.78%. For a 12 mm panel, 17.5 mm frame offset, 10.5 mm door offset and 16.17 mm from G to the door edge, the closed and minimum gaps are both 1.252 mm. Across 181 half-degree samples the smallest EF to CDG gap is 0.782 mm closed. The smallest spacer to link gap is 0.817 mm at 90 degrees. The Ø15 corner paths clear the opposite mount envelopes by at least 0.922 mm. Values are nominal geometric estimates. Verify on printed parts.

[Fit report](fit_check.json)

[Countersunk screw data](https://fullerfasteners.com/tech/din-7991-specifications-hex-socket-countersunk-head-cap-screws/) · [Hex nut data](https://www.westfieldfasteners.co.uk/Standards/Nut_Hex_M.html)

Use `python action_make_all.py` for the full build. After changes to the setup, run `python tests/test_hinge.py` at the repository root. Run `python hinge/measure.py` to compare against the local 3MF archives.

Check dimensions, units and CAD options in the definition. Record measured values and assumptions separately.
<!-- oomp:readme:end -->
