<!-- oomp:readme:start -->
# Six-bar corner mount

Eight-piece 3×4 OOBB hinge prototype with seven M3 screw pivots and four beam clamps. Dry-fit hardware before loading.

**Inspiration** · [ClearSwing 90 – Concealed Multi-Link Hinge](https://www.printables.com/model/1908262-clearswing-90-concealed-multi-link-hinge) by Cuplcompg on Printables. The original assembly guide credits ClearSwing 3D. The six-bar design adapts the seven-pivot motion from ClearSwing 90. The original guide and Light, Middle and Hard 3MF files informed our measurements. The OOBB plates, split links, screw seats and nut recesses are new.

[![Blender render of Six-bar corner mount](installed.jpg)](installed.jpg)

For a door on a cabinet side. The smallest gap is 1.25 mm at closure with the default 12 mm door.

> This is an entirely AI-generated coding project. The source code is largely unreadable by humans, but usable generated files are included. It is published so others can use their own AI tools to understand, modify and regenerate the design.

AI-generated CAD images and instructions. Errors possible.

[Project overview](../../README.md) · [Blender scenes](../../presentation/hinges.blend) · [AI notes](README_AI.md)

## 3D Print

[Offline configurator](hinge.html) · [Print set · 3MF](working.3mf) · [Print set · STL](3dpr.stl) · [Print layout · SCAD](3dpr.scad) · [Bed positions](plates.yaml) · [Assembly view](assembly.png) · [Assembled](assembled.scad) · [Exploded](exploded.scad) · [Animate](animation.scad) · [Interference test](test.scad) · [Corner access](clearance.scad) · [Assembly · GLB](assembly.glb) · [Pivot sections](pivots.svg) · [Reference motion](clearswing.svg) · [OOBB motion](oobb.svg) · [Plate outlines](plates.svg) · [Measured centres](measured_centres.csv)

**Set the slicer pause before printing the lower arms.**

Print one of each piece. Use the supplied orientations with the plate backs flat. Review supports on the horizontal lug bores and countersinks. Keep supports out of the buried nut cavities. The 3MF contains meshes only. Set a manual pause in the slicer after printing up to 4.4 mm and before the first roof layer. Insert five M3 nuts into arm_CDG_bottom and four into arm_EF_bottom. Verify that each nut sits below the nozzle path. Resume to enclose them. Leave the four printed spacers on the lower arms intact. Check free rotation at all seven pivots.

## Parts

| View | Piece | File name in this folder |
| --- | --- | --- |
| <img src="frame_AB.png" alt="frame AB" width="84"> | 1. frame AB | `frame_AB.stl` |
| <img src="door_FG.png" alt="door FG" width="84"> | 2. door FG | `door_FG.stl` |
| <img src="arm_AC.png" alt="arm AC" width="84"> | 3. arm AC | `arm_AC.stl` |
| <img src="arm_BDE.png" alt="arm BDE" width="84"> | 4. arm BDE | `arm_BDE.stl` |
| <img src="arm_EF_top.png" alt="arm EF top" width="84"> | 5. arm EF top | `arm_EF_top.stl` |
| <img src="arm_EF_bottom.png" alt="arm EF bottom" width="84"> | 6. arm EF bottom | `arm_EF_bottom.stl` |
| <img src="arm_CDG_top.png" alt="arm CDG top" width="84"> | 7. arm CDG top | `arm_CDG_top.stl` |
| <img src="arm_CDG_bottom.png" alt="arm CDG bottom" width="84"> | 8. arm CDG bottom | `arm_CDG_bottom.stl` |

## Assembly

Use four M3 countersunk mounting screws per plate, driven from the hinge side into the frame or door. The model shows M3×12 with 9 mm penetration through a 3 mm plate. Select the actual thread and length for the substrate. The clearance view shows the alternative M6 corner hardware. The linkage uses eleven M3×20 countersunk screws measured including the head and eleven DIN 934 M3 nuts. The rotating parts have plain Ø3.6 OOBB M3 holes. The screws themselves act as axles. No pins or sleeves are required. Stock OOBB M3 countersunk primitives define the Ø3.6 printed bore, Ø7.2 × 1.9 cutter and Ø5.8 × 1.7 nominal head. Locate each cutter so the nominal screw seats flush at the bore transition. Use a 6 AF pocket 2.8 deep. Check actual screws and a printed seat before assembly. Head profiles and printer tolerances affect flushness.

1. Pair the EF cheeks around E on BDE and F on the door. Pair CDG around C on AC, D on BDE and G on the door. Align the plain M3 bores.
2. Seat both upper arms on the four integral spacers. Install the four clamp screws into the buried nuts, then the five pivot screws. Tighten the clamps against the printed shoulders. Leave the pivots free to turn.
3. Seat the remaining nuts in the underside pockets of the upper frame ears. Fit A and B between the ears. Pass each screw through its nut, the moving arm and into the lower guide. Avoid crushing the printed web.
4. Test the full movement by hand before mounting. Check the M6 corner nuts and driver access. Neighbouring M3 and M6 positions may be alternatives.

The moving stack is 20.8 mm. Nominal screw tip recess is 0.8 mm in the paired arms and 1 mm in the frame guides. Check seating, wear from the threaded shafts, print tolerance, clamp torque and load capacity on a prototype. Defer the tighter 3×3 version. The eight prints occupy 55.876 × 57.470 mm in plan at 0 degrees. This reduces the previous rectangular area by 8.78%. For a 12 mm panel, 17.5 mm frame offset, 10.5 mm door offset and 16.17 mm from G to the door edge, the closed and minimum gaps are both 1.252 mm. Across 181 half-degree samples the smallest EF to CDG gap is 0.782 mm closed. The smallest spacer to link gap is 0.817 mm at 90 degrees. The Ø15 corner paths clear the opposite mount envelopes by at least 0.922 mm. Values are nominal geometric estimates. Verify on printed parts.
<!-- oomp:readme:end -->
