# OOBB concealed hinge lab · AI guide

<!-- workshop:start -->
## Recreate the featured design

[Design](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/README.md) · [Part notes](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/README_AI.md) · [Edit inputs](config/part_details/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/working.yaml) · [Resolved record](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/working.yaml) · [Populated record](parts_source/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/working.yaml)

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

[Layout SCAD](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/3dpr.scad) · [Layout STL](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/3dpr.stl) · [Printer project](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/working.3mf) · [Plate assignments](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/plates.yaml) · [Assembly PDF](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/assembly/assembly_instructions.pdf) · [First of 8 indexed pieces](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/part_1/)

## Rebuild the documentation

Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy. Each design has its own `parts/<full-id>/README_AI.md`. Run `python working_showcase.py` to refresh the workshop sections and `python working_showcase.py --check` to detect drift. Run `python working_showcase.py --render` to rebuild the [Blender scene](presentation/hinges.blend).
<!-- workshop:end -->

[Overview](README.md) · [Part definitions](config/part_details/README.md) · [CAD options](CAD_BUILDING.md) · [Helper gallery](helper/README.md)

This project is largely AI-generated and intended for reuse by AI assistants and their users. Check each design against its actual application and record what remains uncertain.

## Credit and provenance

The corner hinge adapts [ClearSwing 90 – Concealed Multi-Link Hinge](https://www.printables.com/model/1908262-clearswing-90-concealed-multi-link-hinge) by Cuplcompg. The attribution evidence is recorded under `hinge.credit` in each source definition. The supplied assembly guide credits ClearSwing 3D in its PDF metadata. Keep the attribution and the link to the main Printables project visible when regenerating the project.

The [ClearSwing animation](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/motion/clearswing/) uses measurements from the supplied files. The [OOBB adaptation](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/motion/six-bar/) retains the AB and FG spans and changes the remaining links, plates and screw joints. FoldFlat uses a separate four-bar construction.

The upstream PDF and 3MF archives stay local. Normal builds use the measurements in the [six-bar definition](config/part_details/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/working.yaml). To repeat the measurement check, place the three downloads at the paths under `hinge.archives` and the guide at `hinge.guide`. Run `python hinge/measure.py` from this checkout. Check the original listing for current terms before reusing upstream files.

## Assembly books

Each kit has a generated `assembly/` folder. Use the [six-bar guide](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/assembly/assembly_instructions.pdf) or the [FoldFlat guide](parts/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/assembly/assembly_instructions.pdf). The printed booklet and offline viewer share the same eight landscape A4 pages. Print the logical pages directly or apply booklet imposition once.

Edit `hinge.assembly_book` in the corresponding source YAML. Populate adds the page settings and resolves the part names. Each step introduces actual component names with `add`. The generator rejects missing or repeated items. The `move` offsets apply only to new items. The `stage_groups` offsets keep loose subassemblies clear while a nut is inserted. Offsets are in mm before the 1.35 illustration multiplier. The first two six-bar steps show a single print pause with the lower meshes cut at 4.4 mm. FoldFlat uses two underside views.

[working_assembly.py](working_assembly.py) reuses the installed pose and the shared Blender worker. The cache checks the worker, mesh bytes and view settings. [The composer](hinge/book.py) uses the OOBB v5 [page plan and sheet layouts](https://github.com/oomlout/oomlout_oobb_version_5/tree/main/presentation/scripts), the official unshaded Oomlout symbol and the wave-drive viewer adapter. Inventory codes come from the parent print index and the corresponding OOMP hardware records. The early M3 nut record supplies its original four words. Identifiers are printed without individual part links. The links on the introductory sheets lead to this project and ClearSwing.

Install [print dependencies](components/print_profiles/requirements.txt) with `python -m pip install -r components/print_profiles/requirements.txt`. Make-all rebuilds the individual files and [two-plate catalogue](output/main/) after hinge generation. Run `python working_3mf.py --slice` to also verify the three 3MF files in Bambu Studio. Set `BAMBU_STUDIO_EXE` for a custom installation. This records slice checks in each plate index. The PLA profile is for checking fit. The proposed PETG build requires a new slice and physical testing.

Use Python with Pillow, ReportLab, svglib, PyMuPDF and the CAD dependencies below. Run `python working_assembly.py` on current populated records with the STLs, assembled SCAD and thumbnails in place. Then run `python action_generate_readmes.py`. A complete rebuild uses `python action_make_all.py`. The GitHub Pages workflow runs `python presentation/scripts/stage_pages.py` to publish the labs, motion examples and guides from main. The lab routes serve the original standalone HTML. Each motion page displays the generated animated SVG. Preview locally with `python -m http.server --directory _assembly_site` after staging. The worksheets assume a supported door and illustrative M3 mounting screws. Select suitable threads for the substrate and check driver access before making a loaded installation.

## Installed views

[Download the editable Blender scene](presentation/hinges.blend) and use the scene selector for **Six-bar corner mount** (54°) or **FoldFlat 90** (72°). Each shows the exported parts and the assembly hardware on a 12 mm door. The workshop, panel finishes and lighting are illustrative. A render does not establish screw holding strength, load capacity or real clearances.

[working_lifestyle.py](working_lifestyle.py) places each print mesh using the lab solver. [The Blender script](presentation/scripts/installed.py) builds the cabinet, materials and cameras, then saves both scenes in one file. Camera position, opening angle and example panel dimensions come from `oobb_details.hinge.installation` and the mechanism geometry. Distances are in millimetres. The model uses 0.01 Blender units per mm with a scene unit scale of 0.1.

With the generated meshes and records available, put Blender on PATH (tested with Blender 5.2.2), install Pillow and run the following from the project root. The first command replaces the generated Blender file. Save hand edits separately.

```powershell
python working_lifestyle.py
python action_generate_readmes.py
```

The README stage uses the [OOBB v5 image sizes](https://github.com/oomlout/oomlout_oobb_version_5/blob/main/README_GUIDELINES.md) and prefers a workshop photograph at `source_file/image_main/working.jpg` if one becomes available. Link the full-resolution image and retain the render credit for the two installation views.

## FoldFlat 90 · Opposed four-bar

The [part definition](config/part_details/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/working.yaml) records the accepted [sketch](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/concepts/fold_flat_90.svg), coordinates and fabrication details. The [assembly guide](parts/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/README.md) covers the four prints. The hinge has its own [standalone panel fit lab](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/labs/fold-flat/). The original six-bar lab is separate.

Use the dependencies below. Run `python action_make_all.py` to build both designs. For a focused build, use the commands below with `oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth` as the OOMP ID and filter for every stage. Run `python tests/test_fold.py` for the four-bar regression tests.

The four-bar solver intersects two circles to place F after subtracting the rotated FG offset from B. The chosen branch matches the closed pose. The generator compares SCAD, Python and browser coordinates at half-degree intervals. It checks printed mesh intersections, the projected tool paths and overtravel into the AF stops. The side gap uses a separate 0.01° sweep of the two panel extremes. View [the report](parts/oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth/fit_check.json). These are nominal checks. Confirm printer fit, the required side margin, the stops and mounting hardware on a prototype.

## Rebuild the hinge study

The [six-bar lab](https://oomlout.github.io/oomlout_oobb_part_hinge_version_5/labs/six-bar/) uses the standalone file `hinge_lab.html`. All controls, geometry, styles and the animated preview are embedded. The builder also publishes identical copies at the previous lab and part paths. Edit `hinge/lab.html.in` and the JavaScript sources in `hinge/` before rebuilding. Opening the finished HTML needs only a browser. If scripting is blocked the file displays an animated preview.

The [source definition](config/part_details/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/working.yaml) records the input archives, SHA-256 digests, mesh sections, pivot names, hardware, grid and assumptions. The local guide's second page identifies the layout at 0°, 45° and 90°. The print bed layout is unrelated to these poses.

Use the project Python environment with the OOMP modules, PyYAML, NumPy, manifold3d, Shapely, trimesh and lxml. The build also uses Node.js (tested with 24), OpenSCAD with the Manifold backend, the shared OOBB and OPSC Python modules and Blender on PATH. The page runs offline. To regenerate both designs from the project root, run

```powershell
python working_oomp_populate.py
python -c "import working_oomp; working_oomp.main(filter='oobb_part_hinge_', wait_for_completion=True)"
python -c "import working_scad; working_scad.main(typ='all', filter='oobb_part_hinge_')"
python working_hinge.py
python working_3mf.py --slice
python working_lifestyle.py
python working_assembly.py
python action_generate_readmes.py
python -m unittest discover -s tests
```

The full `python action_make_all.py` includes the hinge, Blender installation and README stages. The browser regression test uses Playwright and Chromium. To verify the input archives independently, install SciPy and run `python hinge/measure.py`. Only use `--write` to refresh the marked measurement block after reviewing the source. The paired lower links share the upper links' centres. The backing plate has no moving pin.

The hinge stage consumes `oobb_details.hinge` and uses the same arm routes, pivot positions and plate layouts as the browser. The compact preset drives the eight STLs, print-only 3MF and assembled GLB. Each named print has a matching `part_N` folder. The original `working.3mf` contains geometry only. The P1S projects include the six-bar pause after 4.4 mm and omit all hardware. See [assembly notes](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/README.md) before printing. The build checks 38 solids at 45°, then sweeps same-layer outlines, plate faces and side hex envelopes through 181 positions. The build reserves Ø15 mm access cylinders at all four corners of each plate and compares the seven SCAD pivot positions with the browser at every sample. The assembly shows four M3×12 screws through the countersunk outer rows of each plate at U = ±7.5 and V = ±22.5 mm. The other M3 holes have straight bores. See `clearance.scad` for the alternative M6 nuts and a 15 mm segment of each cylinder. Results are in [fit_check.json](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/fit_check.json).

## OpenSCAD and fit tests

Populate declares one seven-field OOMP ID per kit. The corner hinge has eight print roles and FoldFlat has four. Each kit keeps its indexed pieces together in its own folder. Width and height count grid units. Depth is the 3 mm attachment plate. See the [shared workflow](https://github.com/oomlout/oomlout_oobb_version_5/blob/main/PROJECT_WORKFLOW.md). The 44 × 59 × 3 mm six-bar plates use 15 mm centres. The frame has 8 M6 and 18 M3 holes. The door has 12 M6 and 20 M3 holes. Each plate has R7 corners, R1.5 on the front and a square mating edge. The shared nut primitive adds two bridge steps on each side of the hex cavity.

The SCAD stage compiles OOBB components and [the motion model](hinge/mechanism.scad) into self-contained files. Use View → Animate in `animation.scad` with 24 FPS and 144 steps. In `test.scad`, change `open_angle` from 0 to 90. F5 shows the assembly in context. F6 leaves only intersections, so an empty object is a pass. A 0.01 mm display relief separates intended hardware contacts. Set `contact_relief=0` to inspect those faces. The full build also checks the nominal assembly at 45° without relief. Edit the YAML and regenerate to change link lengths and the corresponding printable outlines together.

## Closed footprint and clamps

The comparator uses the X and Y extrema of all eight printed meshes at 0°. The earlier assembly measured 64.690 × 54.421 mm. The close-fit model measures 55.876 × 57.470 mm, an 8.78% reduction in rectangular plan area. The lab reports the same dimensions from the plate and arm outlines. The metric excludes the cabinet panels.

Each EF and CDG lower half has two integral Ø6.4 × 7.2 mm cylindrical spacers with Ø3.6 mm bores. Their top faces bear directly on the upper half. Four M3 clamp screws set the separation, while seven M3 pivot screws pass through plain clearance bores. There are no separate pins or sleeves. Positive offsets are perpendicular to the span in its local XY plane. Negative insets put the inner clamps beyond E and C. The other two clamp centres sit 5.50 mm and 4.45 mm off the EF and DG span lines near F and G. Check the specific screw stock and free movement in a print.

## Equal beam layers

The upper and lower EF and CDG cheeks and the middle AC and BDE links are each 6.8 mm thick. The two 0.2 mm running gaps bring the stack to 20.8 mm. The frame has 8 mm upper ears, 7.6 mm openings and 5.4 mm guides. Use M3×20 countersunk screws throughout. The buried nut pause remains at Z = 4.4 mm.

The corner centres are 45 mm apart along the pivot axes. Reserving Ø15 mm at each end leaves 30 mm. The moving stack clears those cylinders by 4.6 mm on each side. The upper frame ear sets the minimum axial clearance at 3.2 mm. A thicker middle layer would soon consume the 0.85 mm web between the door tabs and neighbouring M6 bores.

## Matching ClearSwing movement

AB and FG match the source centres. The other six spans and two turns allow room for the larger screw seats and printed spacers. Compare G displacement at matching door angles after subtracting the closed G position for each design. At 10° it has pulled back 5.558 mm against 5.786 mm in the reference. The largest two-dimensional displacement difference is 1.211 mm through 90°. The reference mounting offsets are assumptions.

The previous 19.69 mm closed gap narrowed to 1.61 mm near 71°. The new minimum occurs at closure and is 1.25 mm on the default 12 mm door. The lab starts closed. Editing **Clearance → Closed gap** sets the overhang to the frame offset minus the closed G coordinate and the requested gap. The linkage remains fixed. Recheck the minimum if changing door thickness.

## Kinematics and limits

Coordinates use A as origin with B below it. The solver sweeps the deflection of CD relative to DB, obtains C from the triangle ABC and locates D on the guide branch. The fixed turns at D set E and G. Circle intersection locates F. Bisection inverts the longest continuous increasing door-angle segment in 0–90°. The 181 samples give door gap and same-layer outline separation. The door gap uses the frame plane extended indefinitely. The displayed panel length is illustrative. Full travel describes the linkage only.

The [measured centres](parts/oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth/measured_centres.csv) are source X,Z positions on each part. For assembled positions use the page's pivot CSV export. The edited link outlines are deformed once to suit the new centres and move rigidly thereafter. Extreme inputs can distort them. Verify travel, plate support, offsets, stack spacing, screw fit, material and load independently before manufacturing.

## Work on a part

1. Read [AGENTS.md](AGENTS.md) and the matching `config/part_details/<id>/working.yaml`. Taxonomy tokens determine the stable folder name. Keep values, units, uncertainty, evidence and helper choices in that record.
2. Run `python working_oomp_populate.py` from the repository root. Compare the generated `parts_source/<id>/working.yaml` with the source and check any `oobb_details` overrides.
3. Run `python action_make_all.py` with the required OOMP and CAD dependencies installed. Confirm that the selected geometry, drawings and exports exist in `parts/<id>/`. Record the checks actually performed.
4. For a documentation-only refresh run `python action_generate_readmes.py`. It reads existing outputs. New part pages are written for populated definitions or normalized packages. A generated block is delimited by `<!-- oomp:readme:start -->` and `<!-- oomp:readme:end -->`. Keep manual notes outside the block.

## Documentation contract

| File | Reader and content |
| --- | --- |
| `README.md` | A person choosing a part. Show the purpose, main view, practical limits and links to finished resources. |
| `README_AI.md` | An assistant resuming work. Link the source record, explain the build, record evidence and identify open checks. |

Use a relative link to each canonical asset. If a part has `oomp_normalized/`, link to its presentation images and printable files directly. Check the manifest for provenance before using files under `original/`, `original_converted/` or `oomp/`. For other parts, use the available CAD outputs in the part directory. A render alone cannot establish a successful physical build.
