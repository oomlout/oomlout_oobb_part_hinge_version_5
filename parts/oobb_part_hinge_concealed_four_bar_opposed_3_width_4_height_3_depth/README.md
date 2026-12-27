<!-- oomp:readme:start -->
# FoldFlat 90

<!-- workshop:start -->
[Open assembly guide](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/parts/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/assembly/assembly_instructions.html) · [Full assembly guide (PDF)](assembly/assembly_instructions.pdf) · [Print project](working.3mf) · [Print layout](3dpr.stl)

[Recreate this exact design](README_AI.md) · [Project overview](../../README.md)
<!-- workshop:end -->

Two facing 3×4 plates and two separate links. The fixed screws go back into the backing and the moving screws go forward into the door. Prototype for fit testing.

**Inspiration** · [ClearSwing 90 – Concealed Multi-Link Hinge](https://www.printables.com/model/1908262-clearswing-90-concealed-multi-link-hinge) by Cuplcompg on Printables. The original assembly guide credits ClearSwing 3D. ClearSwing 90 inspired the original six-bar project in this collection. FoldFlat uses a separate four-bar mechanism with opposing mounting plates. Its dimensions do not come from the ClearSwing files.

[Open guide](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/parts/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/assembly/assembly_instructions.html) · [Full assembly guide (PDF)](https://raw.githubusercontent.com/oomlout/oomlout_oobb_part_hinge_version_5/main/parts/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/assembly/assembly_instructions.pdf) · [Offline assembly guide (HTML)](https://raw.githubusercontent.com/oomlout/oomlout_oobb_part_hinge_version_5/main/parts/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/assembly/assembly_instructions.html)

[![Blender render of FoldFlat 90](installed.jpg)](installed.jpg)

[Open lab](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/labs/fold-flat/) · [Watch motion](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/motion/fold-flat/)

For backing directly behind the door. The plates face each other across a 25 mm closed depth. A 1.25 mm side gap leaves just 0.28 mm during opening.

> This is an entirely AI-generated coding project. The source code is largely unreadable by humans, but usable generated files are included. It is published so others can use their own AI tools to understand, modify and regenerate the design.

AI-generated CAD images and instructions. Errors possible.

[Project overview](../../README.md) · [Blender scenes](../../presentation/hinges.blend) · [AI notes](README_AI.md)

## 3D Print

[P1S project](p1s/working.3mf) · [Piece index](pieces.json) · [Geometry only · 3MF](working.3mf) · [Print set · STL](3dpr.stl) · [Print layout · SCAD](3dpr.scad) · [Bed positions](plates.yaml) · [Assembly view](assembly.png) · [Assembled](assembled.scad) · [Exploded](exploded.scad) · [Animate](animation.scad) · [Interference test](test.scad) · [Corner access](clearance.scad) · [Assembly · GLB](assembly.glb) · [Plate outlines](plates.svg)

The P1S project uses PLA for a fit check. Change the profile and slice again for PETG. No pause. Remove support from the fork slots and clear the nut pockets before inserting the four pivot nuts.

PETG proposed at 0.2 mm layers. Print the mounting faces down and arms flat as supplied. Review support under the horizontal bores, hex recesses and seats. Clear the 4.6 mm slots before assembly. There is no mid-print nut insertion.

## Parts

| View | Piece | Named export and individual files |
| --- | --- | --- |
| <img src="back_AB.png" alt="back AB" width="84"> | [1. back AB](part_1/) | `back_AB.stl` · [STL](part_1/3dpr.stl) · [SCAD](part_1/3dpr.scad) |
| <img src="door_FG.png" alt="door FG" width="84"> | [2. door FG](part_2/) | `door_FG.stl` · [STL](part_2/3dpr.stl) · [SCAD](part_2/3dpr.scad) |
| <img src="arm_AF.png" alt="arm AF" width="84"> | [3. arm AF](part_3/) | `arm_AF.stl` · [STL](part_3/3dpr.stl) · [SCAD](part_3/3dpr.scad) |
| <img src="arm_BG.png" alt="arm BG" width="84"> | [4. arm BG](part_4/) | `arm_BG.stl` · [STL](part_4/3dpr.stl) · [SCAD](part_4/3dpr.scad) |

## Assembly

Four M3×12 countersunk pivot screws including head and four M3 nuts (5.5 mm across flats, 2.4 mm thick). OOBB Ø3.6 running holes and 6 mm AF by 2.8 mm inside nut recesses with overhang relief. Pivot heads face out on opposite sides. Use the exposed M3 countersinks to mount both plates from the inside. The assembly shows four more M3×12 per plate at U=±7.5, V=±22.5 mm with 9 mm nominal penetration. Choose length and thread for the actual substrate. The M6 corner nuts in the clearance view are an alternative to adjacent M3 screws.

[Open guide](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/parts/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/assembly/assembly_instructions.html) · [Full assembly guide (PDF)](https://raw.githubusercontent.com/oomlout/oomlout_oobb_part_hinge_version_5/main/parts/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/assembly/assembly_instructions.pdf) · [Offline assembly guide (HTML)](https://raw.githubusercontent.com/oomlout/oomlout_oobb_part_hinge_version_5/main/parts/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/assembly/assembly_instructions.html)

Gather the parts on page 3. Use the pictures below alongside the booklet. The small box in each picture shows what to add.

### 1. Fasten the backing plate

Set the wider AB plate against the fixed panel with fork A below B. Drive four flush mounting screws back through the outer-row countersinks.

[<img src="assembly/cards/step_01.png" width="410" alt="Step 1. Fasten the backing plate">](assembly/cards/step_01.png)

### 2. Fasten the door plate

Position the narrower FG plate on the rear of the door with F below G. Drive its four screws forward into the door. Support the door partly open so both pairs of forks face each other.

[<img src="assembly/cards/step_02.png" width="410" alt="Step 2. Fasten the door plate">](assembly/cards/step_02.png)

### 3. Load the lower nuts

From the open side of the lower forks at A and F, slide an M3 nut into each slot. Press both nuts down into the recesses in the thick ears.

[<img src="assembly/cards/step_03.png" width="410" alt="Step 3. Load the lower nuts">](assembly/cards/step_03.png)

### 4. Fit the long link

Slide the longer AF link between the lower ears. Align its holes with the seated nuts at A and F. Keep the panel supported.

[<img src="assembly/cards/step_04.png" width="410" alt="Step 4. Fit the long link">](assembly/cards/step_04.png)

### 5. Secure AF from below

Look from underneath. Feed two M3 x 12 screws upwards through the countersinks and nuts, through AF and into the thin guides. Seat the heads without pinching the link.

[<img src="assembly/cards/step_05.png" width="410" alt="Step 5. Secure AF from below">](assembly/cards/step_05.png)

### 6. Load the upper nuts

Slide the remaining nuts into forks B and G. Press them upwards into the thick ears. Hold them in place with a small dab of removable putty if needed.

[<img src="assembly/cards/step_06.png" width="410" alt="Step 6. Load the upper nuts">](assembly/cards/step_06.png)

### 7. Fit the short link

Slide the shorter BG link into the upper forks. Adjust the supported door until B and G line up without forcing the link.

[<img src="assembly/cards/step_07.png" width="410" alt="Step 7. Fit the short link">](assembly/cards/step_07.png)

### 8. Secure BG from above

Insert the final two M3 x 12 screws down through B and G. Seat the heads against the thick ears. Move the supported door slowly between the stops and check both side gaps.

[<img src="assembly/cards/step_08.png" width="410" alt="Step 8. Secure BG from above">](assembly/cards/step_08.png)

## Fit

Nominal 0.4 mm total axial and 0.6 mm diametral running clearance. The 12 mm screw reaches 1.6 mm into the guide. The two arms run on opposite sides of the centre plane. Mounting choices near a lug may compete for head space. Fit the mounting screws before joining the plates.

The 44 × 59 mm backing has 10 M6 and 15 countersunk M3 positions. The 41 × 59 mm moving plate has 10 M6 and 17 countersunk M3 positions. Both use R7 corners, a 1.5 mm exposed edge round and square mating edges. Local U runs right. Looking down on the print bed, local V runs up. The fixed plate mounts with increasing V towards negative assembly Z. AF centres are 27.54088 mm apart and BG centres are 19.72942 mm apart. The link centres are 6 mm either side of the axial midplane, with 4.2 mm arms in 4.6 mm slots. Each fork has a 5.8 mm locking ear and a 3 mm guide. The 30° nut orientation puts a flat toward the narrow outer wall at G. The 181-pose STL sweep places moving plastic between X=0.969 and 43.550 mm, with 0.9 mm axial separation from the Ø15 corner cylinders. Independent 0.01 degree panel sampling gives 0.280 mm minimum at about 8.6 degrees on the hinge side. A 1.75 mm side gap would raise it to 0.780 mm.

A 360 × 12 mm door overhangs the fixed plate by 4 mm at the hinge edge. The example has 1.25 mm free on either side. The 25 mm separation is measured between the two mounting surfaces with 19 mm clear between plate faces. Ø15 tool cylinders extend 15 mm inwards from each face. The opposite plate limits driver access. No load rating. Print accuracy, stiffness, wear, stop strength, hardware fit and installation tolerances need physical validation.
<!-- oomp:readme:end -->
