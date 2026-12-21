<!-- oomp:readme:start -->
# FoldFlat 90

Two facing 3×4 plates and two separate links. The fixed screws go back into the backing and the moving screws go forward into the door. Prototype for fit testing.

**Inspiration** · [ClearSwing 90 – Concealed Multi-Link Hinge](https://www.printables.com/model/1908262-clearswing-90-concealed-multi-link-hinge) by Cuplcompg on Printables. The original assembly guide credits ClearSwing 3D. ClearSwing 90 inspired the original six-bar project in this collection. FoldFlat uses a separate four-bar mechanism with opposing mounting plates. Its dimensions do not come from the ClearSwing files.

[![Blender render of FoldFlat 90](installed.jpg)](installed.jpg)

For backing directly behind the door. The plates face each other across a 25 mm closed depth. A 1.25 mm side gap leaves just 0.28 mm during opening.

> This is an entirely AI-generated coding project. The source code is largely unreadable by humans, but usable generated files are included. It is published so others can use their own AI tools to understand, modify and regenerate the design.

AI-generated CAD images and instructions. Errors possible.

[Project overview](../../README.md) · [Blender scenes](../../presentation/hinges.blend) · [AI notes](README_AI.md)

## 3D Print

[Offline configurator](hinge.html) · [Print set · 3MF](working.3mf) · [Print set · STL](3dpr.stl) · [Print layout · SCAD](3dpr.scad) · [Bed positions](plates.yaml) · [Assembly view](assembly.png) · [Assembled](assembled.scad) · [Exploded](exploded.scad) · [Animate](animation.scad) · [Interference test](test.scad) · [Corner access](clearance.scad) · [Assembly · GLB](assembly.glb) · [OOBB motion](oobb.svg) · [Plate outlines](plates.svg)

PETG proposed at 0.2 mm layers. Print the mounting faces down and arms flat as supplied. Review support under the horizontal bores, hex recesses and seats. Clear the 4.6 mm slots before assembly. There is no mid-print nut insertion.

## Parts

| View | Piece | File name in this folder |
| --- | --- | --- |
| <img src="back_AB.png" alt="back AB" width="84"> | 1. back AB | `back_AB.stl` |
| <img src="door_FG.png" alt="door FG" width="84"> | 2. door FG | `door_FG.stl` |
| <img src="arm_AF.png" alt="arm AF" width="84"> | 3. arm AF | `arm_AF.stl` |
| <img src="arm_BG.png" alt="arm BG" width="84"> | 4. arm BG | `arm_BG.stl` |

## Assembly

Four M3×12 countersunk pivot screws including head and four M3 nuts (5.5 mm across flats, 2.4 mm thick). OOBB Ø3.6 running holes and 6 mm AF by 2.8 mm inside nut recesses with overhang relief. Pivot heads face out on opposite sides. Use the exposed M3 countersinks to mount both plates from the inside. The assembly shows four more M3×12 per plate at U=±7.5, V=±22.5 mm with 9 mm nominal penetration. Choose length and thread for the actual substrate. The M6 corner nuts in the clearance view are an alternative to adjacent M3 screws.

Mount the two plates separately with the forks facing one another. Seat each M3 nut from the open side of its fork. Hold with a dab of removable putty if needed. Put the longer link between A and F and the shorter between B and G. Insert each screw from its outer countersink through the captive nut, the link and into the thin guide. Tighten against the thick ear only. Check that the door moves freely between stops without forcing the links.

## Fit

Nominal 0.4 mm total axial and 0.6 mm diametral running clearance. The 12 mm screw reaches 1.6 mm into the guide. The two arms run on opposite sides of the centre plane. Mounting choices near a lug may compete for head space. Fit the mounting screws before joining the plates.

The 44 × 59 mm backing has 10 M6 and 15 countersunk M3 positions. The 41 × 59 mm moving plate has 10 M6 and 17 countersunk M3 positions. Both use R7 corners, a 1.5 mm exposed edge round and square mating edges. Local U runs right. Looking down on the print bed, local V runs up. The fixed plate mounts with increasing V towards negative assembly Z. AF centres are 27.54088 mm apart and BG centres are 19.72942 mm apart. The link centres are 6 mm either side of the axial midplane, with 4.2 mm arms in 4.6 mm slots. Each fork has a 5.8 mm locking ear and a 3 mm guide. The 30° nut orientation puts a flat toward the narrow outer wall at G. The 181-pose STL sweep places moving plastic between X=0.969 and 43.550 mm, with 0.9 mm axial separation from the Ø15 corner cylinders. Independent 0.01 degree panel sampling gives 0.280 mm minimum at about 8.6 degrees on the hinge side. A 1.75 mm side gap would raise it to 0.780 mm.

A 360 × 12 mm door overhangs the fixed plate by 4 mm at the hinge edge. The example has 1.25 mm free on either side. The 25 mm separation is measured between the two mounting surfaces with 19 mm clear between plate faces. Ø15 tool cylinders extend 15 mm inwards from each face. The opposite plate limits driver access. No load rating. Print accuracy, stiffness, wear, stop strength, hardware fit and installation tolerances need physical validation.
<!-- oomp:readme:end -->
