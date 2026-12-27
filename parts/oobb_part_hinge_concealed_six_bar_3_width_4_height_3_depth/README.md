<!-- oomp:readme:start -->
# Six-bar corner mount

<!-- workshop:start -->
[Open assembly guide](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/assembly/assembly_instructions.html) · [Full assembly guide (PDF)](assembly/assembly_instructions.pdf) · [Print project](working.3mf) · [Print layout](3dpr.stl)

**Before you print** — The example uses a 12 mm door and a calculated 1.25 mm minimum gap at closure. Check the actual edge clearance before drilling.

[Recreate this exact design](README_AI.md) · [Project overview](../../README.md)
<!-- workshop:end -->

Eight-piece 3×4 OOBB hinge prototype with seven M3 screw pivots and four beam clamps. Dry-fit hardware before loading.

**Inspiration** · [ClearSwing 90 – Concealed Multi-Link Hinge](https://www.printables.com/model/1908262-clearswing-90-concealed-multi-link-hinge) by Cuplcompg on Printables. The original assembly guide credits ClearSwing 3D. The six-bar design adapts the seven-pivot motion from ClearSwing 90. The original guide and Light, Middle and Hard 3MF files informed our measurements. The OOBB plates, split links, screw seats and nut recesses are new.

[Open guide](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/assembly/assembly_instructions.html) · [Full assembly guide (PDF)](https://raw.githubusercontent.com/oomlout/oomlout_oobb_part_hinge_version_5/main/parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/assembly/assembly_instructions.pdf) · [Offline assembly guide (HTML)](https://raw.githubusercontent.com/oomlout/oomlout_oobb_part_hinge_version_5/main/parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/assembly/assembly_instructions.html)

[![Blender render of Six-bar corner mount](installed.jpg)](installed.jpg)

[Open lab](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/labs/six-bar/) · [Watch motion](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/motion/six-bar/) · [ClearSwing motion](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/motion/clearswing/)

For a door on a cabinet side. The smallest gap is 1.25 mm at closure with the default 12 mm door.

> This is an entirely AI-generated coding project. The source code is largely unreadable by humans, but usable generated files are included. It is published so others can use their own AI tools to understand, modify and regenerate the design.

AI-generated CAD images and instructions. Errors possible.

[Project overview](../../README.md) · [Blender scenes](../../presentation/hinges.blend) · [AI notes](README_AI.md)

## 3D Print

[P1S project](p1s/working.3mf) · [Piece index](pieces.json) · [Geometry only · 3MF](working.3mf) · [Print set · STL](3dpr.stl) · [Print layout · SCAD](3dpr.scad) · [Bed positions](plates.yaml) · [Assembly view](assembly.png) · [Assembled](assembled.scad) · [Exploded](exploded.scad) · [Animate](animation.scad) · [Interference test](test.scad) · [Corner access](clearance.scad) · [Assembly · GLB](assembly.glb) · [Pivot sections](pivots.svg) · [Plate outlines](plates.svg) · [Measured centres](measured_centres.csv)

The P1S project uses PLA for a fit check. Change the profile and slice again for PETG. Pause after 4.4 mm. Seat five M3 nuts in CDG bottom and four in EF bottom below the nozzle path. Keep supports out of the pockets. Inspect the bridges before use.

Print one of each piece. Use the supplied orientations with the plate backs flat. Review supports on the horizontal lug bores and countersinks. Keep supports out of the buried nut cavities. The P1S project includes the pause. For the geometry-only working.3mf or STL, set a manual pause in the slicer after printing up to 4.4 mm and before the first roof layer. Insert five M3 nuts into arm_CDG_bottom and four into arm_EF_bottom. Verify that each nut sits below the nozzle path. Resume to enclose them. Leave the four printed spacers on the lower arms intact. Check free rotation at all seven pivots.

## Parts

| View | Piece | Named export and individual files |
| --- | --- | --- |
| <img src="frame_AB.png" alt="frame AB" width="84"> | [1. frame AB](part_1/) | `frame_AB.stl` · [STL](part_1/3dpr.stl) · [SCAD](part_1/3dpr.scad) |
| <img src="door_FG.png" alt="door FG" width="84"> | [2. door FG](part_2/) | `door_FG.stl` · [STL](part_2/3dpr.stl) · [SCAD](part_2/3dpr.scad) |
| <img src="arm_AC.png" alt="arm AC" width="84"> | [3. arm AC](part_3/) | `arm_AC.stl` · [STL](part_3/3dpr.stl) · [SCAD](part_3/3dpr.scad) |
| <img src="arm_BDE.png" alt="arm BDE" width="84"> | [4. arm BDE](part_4/) | `arm_BDE.stl` · [STL](part_4/3dpr.stl) · [SCAD](part_4/3dpr.scad) |
| <img src="arm_EF_top.png" alt="arm EF top" width="84"> | [5. arm EF top](part_5/) | `arm_EF_top.stl` · [STL](part_5/3dpr.stl) · [SCAD](part_5/3dpr.scad) |
| <img src="arm_EF_bottom.png" alt="arm EF bottom" width="84"> | [6. arm EF bottom](part_6/) | `arm_EF_bottom.stl` · [STL](part_6/3dpr.stl) · [SCAD](part_6/3dpr.scad) |
| <img src="arm_CDG_top.png" alt="arm CDG top" width="84"> | [7. arm CDG top](part_7/) | `arm_CDG_top.stl` · [STL](part_7/3dpr.stl) · [SCAD](part_7/3dpr.scad) |
| <img src="arm_CDG_bottom.png" alt="arm CDG bottom" width="84"> | [8. arm CDG bottom](part_8/) | `arm_CDG_bottom.stl` · [STL](part_8/3dpr.stl) · [SCAD](part_8/3dpr.scad) |

## Assembly

Use four M3 countersunk mounting screws per plate, driven from the hinge side into the frame or door. The model shows M3×12 with 9 mm penetration through a 3 mm plate. Select the actual thread and length for the substrate. The clearance view shows the alternative M6 corner hardware. The linkage uses eleven M3×20 countersunk screws measured including the head and eleven DIN 934 M3 nuts. The rotating parts have plain Ø3.6 OOBB M3 holes. The screws themselves act as axles. No pins or sleeves are required. Stock OOBB M3 countersunk primitives define the Ø3.6 printed bore, Ø7.2 × 1.9 cutter and Ø5.8 × 1.7 nominal head. Locate each cutter so the nominal screw seats flush at the bore transition. Use a 6 AF pocket 2.8 deep. Check actual screws and a printed seat before assembly. Head profiles and printer tolerances affect flushness.

[Open guide](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/assembly/assembly_instructions.html) · [Full assembly guide (PDF)](https://raw.githubusercontent.com/oomlout/oomlout_oobb_part_hinge_version_5/main/parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/assembly/assembly_instructions.pdf) · [Offline assembly guide (HTML)](https://raw.githubusercontent.com/oomlout/oomlout_oobb_part_hinge_version_5/main/parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/assembly/assembly_instructions.html)

Gather the parts on page 3. Use the pictures below alongside the booklet. The small box in each picture shows what to add.

### 1. Load the five CDG nuts

Pause the print at Z = 4.4 mm before the pocket roofs. Press five M3 nuts flat into the longer lower arm. Leave the printer paused.

[<img src="assembly/cards/step_01.png" width="410" alt="Step 1. Load the five CDG nuts">](assembly/cards/step_01.png)

### 2. Load the four EF nuts

At the same pause, seat four M3 nuts in the shorter lower arm. Check that all nine sit below the nozzle path. Resume the print to close the pockets and finish the spacers.

[<img src="assembly/cards/step_02.png" width="410" alt="Step 2. Load the four EF nuts">](assembly/cards/step_02.png)

### 3. Mount the frame plate

Keep the prints loose on the bench for a trial assembly. For installation, fasten AB to the cabinet side through the four outer-row countersinks. Put the thick ears above the slots.

[<img src="assembly/cards/step_03.png" width="410" alt="Step 3. Mount the frame plate">](assembly/cards/step_03.png)

### 4. Seat the two frame nuts

Slide one M3 nut into each fork and press it up into the hex recess under the thick ear. Use removable putty to hold it while the links go in.

[<img src="assembly/cards/step_04.png" width="410" alt="Step 4. Seat the two frame nuts">](assembly/cards/step_04.png)

### 5. Fit the middle links

Slip the two-hole link AC into fork A and the three-hole link BDE into fork B. Align C and D on the long CDG lower arm and E on EF. Keep the posts facing up.

[<img src="assembly/cards/step_05.png" width="410" alt="Step 5. Fit the middle links">](assembly/cards/step_05.png)

### 6. Set the frame pivots

Insert two M3 x 20 screws from above through the captive nuts. Guide their tips through the links into the thin lower ears. Lock each head against the thick ear and check both links swing freely.

[<img src="assembly/cards/step_06.png" width="410" alt="Step 6. Set the frame pivots">](assembly/cards/step_06.png)

### 7. Orient the door plate

Offer up FG with the flat back against the door. Line up the two tongues with F on EF and G on CDG. Mark the mounting holes while supporting the door.

[<img src="assembly/cards/step_07.png" width="410" alt="Step 7. Orient the door plate">](assembly/cards/step_07.png)

### 8. Fasten the door plate

Fasten FG through the four outer-row countersinks. Support the door and bring the tongues back onto the lower arms. Keep all four mounting heads flush.

[<img src="assembly/cards/step_08.png" width="410" alt="Step 8. Fasten the door plate">](assembly/cards/step_08.png)

### 9. Close both arms

Lower the EF and CDG tops over the matching bottom halves with the countersinks facing up. Each top must rest on both of its printed posts.

[<img src="assembly/cards/step_09.png" width="410" alt="Step 9. Close both arms">](assembly/cards/step_09.png)

### 10. Tighten the four clamps

Use four M3 x 20 screws through the end and offset posts. Tighten evenly until the printed shoulders meet. Keep the centre links free.

[<img src="assembly/cards/step_10.png" width="410" alt="Step 10. Tighten the four clamps">](assembly/cards/step_10.png)

### 11. Pin the EF link

Run two M3 x 20 screws through E and F into the buried nuts. Check that BDE and the door tongue rotate freely.

[<img src="assembly/cards/step_11.png" width="410" alt="Step 11. Pin the EF link">](assembly/cards/step_11.png)

### 12. Complete the CDG link

Fit the last three M3 x 20 screws at C, D and G. Check every head sits flush. Support the door through a slow 0 to 90 degree sweep and stop if any joint binds.

[<img src="assembly/cards/step_12.png" width="410" alt="Step 12. Complete the CDG link">](assembly/cards/step_12.png)

## Fit

The moving stack is 20.8 mm. Nominal screw tip recess is 0.8 mm in the paired arms and 1 mm in the frame guides. Check seating, wear from the threaded shafts, print tolerance, clamp torque and load capacity on a prototype. Defer the tighter 3×3 version. The eight prints occupy 55.876 × 57.470 mm in plan at 0 degrees. This reduces the previous rectangular area by 8.78%. For a 12 mm panel, 17.5 mm frame offset, 10.5 mm door offset and 16.17 mm from G to the door edge, the closed and minimum gaps are both 1.252 mm. Across 181 half-degree samples the smallest EF to CDG gap is 0.782 mm closed. The smallest spacer to link gap is 0.817 mm at 90 degrees. The Ø15 corner paths clear the opposite mount envelopes by at least 0.922 mm. Values are nominal geometric estimates. Verify on printed parts.
<!-- oomp:readme:end -->
