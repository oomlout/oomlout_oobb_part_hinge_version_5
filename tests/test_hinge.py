"""Regression checks for the generated standalone files, including a file:// browser run."""
import json
import math
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET

import yaml

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

ROOT = Path(__file__).resolve().parents[1]
ID = "oobb_part_hinge_concealed_six_bar_3_width_4_height_3_depth"
FOLDER = ROOT/"parts"/ID
RELEASE = ROOT/"hinge_lab.html"


class HingeTests(unittest.TestCase):
    def test_source_and_outputs(self):
        portable = RELEASE.read_bytes()
        for path in (ROOT/"hinge/lab.html", FOLDER/"hinge.html"):
            self.assertEqual(path.read_bytes(), portable)
        for placeholder in (b"__INPUT__", b"__LIBRARY__", b"__APP__", b"__PREVIEW__", b"__ASSEMBLY__"):
            self.assertNotIn(placeholder, portable)
        cfg = yaml.safe_load((ROOT/"config/part_details"/ID/"working.yaml").read_bytes())["hinge"]
        for stage in ("parts_source", "parts"):
            data = yaml.safe_load((ROOT/stage/ID/"working.yaml").read_bytes())
            self.assertEqual(cfg, data["hinge"])
            self.assertEqual(cfg, data["oobb_details"]["hinge"])
            self.assertEqual([data[f"taxonomy_{i}"] for i in range(1,8)],
                             ["oobb","part","hinge","concealed_six_bar","3_width","4_height","3_depth"])
            details = data["oobb_details"]
            self.assertEqual([details[k] for k in ("width","height","depth")], [3,4,3])
            self.assertTrue(details["run_scad"])
            self.assertEqual([p["index"] for p in details["hinge_pieces"]], list(range(1,9)))
        for name in ("oobb", "clearswing"):
            svg = ET.parse(FOLDER/(name+".svg"))
            self.assertTrue(svg.findall(".//{*}animateTransform"))
        plate = ET.parse(FOLDER/"plates.svg")
        self.assertEqual(plate.getroot().get("width"), "93mm")
        self.assertEqual(len(plate.findall(".//{*}circle")), 58)

    def test_print_set(self):
        import trimesh
        scene = trimesh.load_scene(FOLDER/"working.3mf")
        self.assertEqual(len(scene.geometry), 8)
        layout = trimesh.load_mesh(FOLDER/"3dpr.stl")
        packed = layout.split(only_watertight=False)
        self.assertEqual(len(packed), 8)
        self.assertTrue(all(obj.is_volume and abs(obj.bounds[0,2])<.0001 for obj in packed))
        manifest = yaml.safe_load((FOLDER/"plates.yaml").read_bytes())
        self.assertEqual(manifest["plate_3dpr_contents"], dict.fromkeys(scene.geometry, 1))
        for obj in packed:
            self.assertTrue(any(abs(piece.bounds-obj.bounds).max()<.0001 for piece in scene.geometry.values()))
        self.assertEqual(len(trimesh.load_scene(FOLDER/"assembly.glb").geometry), 38)
        self.assertEqual({yaml.safe_load(p.read_bytes())["role"] for p in FOLDER.glob("part_*/piece.yaml")},
                         set(scene.geometry))
        for role, piece in scene.geometry.items():
            self.assertTrue((FOLDER/(role+".scad")).is_file())
            obj = trimesh.load_mesh(FOLDER/(role+".stl"))
            self.assertTrue(obj.is_volume and piece.is_volume)
            self.assertEqual(len(obj.split(only_watertight=False)), 1)
            self.assertAlmostEqual(obj.volume, piece.volume, delta=.02)
            self.assertAlmostEqual(obj.bounds[0,2], 0, places=4)
            if role in ("arm_AC","arm_BDE"):
                loops = obj.section([0,0,1],[0,0,1]).discrete
                self.assertEqual(len(loops),3 if role=="arm_AC" else 4)
                for diameter in sorted(p[:,0].max()-p[:,0].min() for p in loops)[:-1]:
                    self.assertAlmostEqual(diameter,3.6,places=3)
            if role.startswith("arm_") and not role.endswith("_bottom"):
                self.assertAlmostEqual(obj.bounds[1,2],6.8,places=4)
            if role.endswith("_bottom"):
                self.assertAlmostEqual(obj.bounds[1,2],14,places=4)
                # The web ends at the same height as the top and middle links.
                web = obj.section([0,0,1],[0,0,6.799]).discrete
                self.assertEqual(len(web),6 if "CDG" in role else 5)
                # Two annular printed spacers reach the top half of each beam.
                for z in (6.801,13.999):
                    lands = obj.section([0,0,1],[0,0,z]).discrete
                    self.assertEqual(sorted(round(float(p[:,1].max()-p[:,1].min()),3)
                                            for p in lands),[3.6,3.6,6.4,6.4])
                # The nut cavities are enclosed sideways and open to the shaft only.
                widths = []
                for z in (.8, 1.45, 3, 4.55, 5.2):
                    loops = obj.section([0,0,1],[0,0,z]).discrete
                    self.assertEqual(len(loops), 6 if "CDG" in role else 5)
                    widths.append(min(p[:,1].max()-p[:,1].min() for p in loops))
                for value, nominal in zip(widths, (3.6, 6.5, 6, 6.5, 3.6)):
                    self.assertAlmostEqual(value, nominal, places=3)
            if role in ("frame_AB","door_FG"):
                # The full tab width must continue from the plate to the rounded end.
                axis,width,count = (1,8.6,4) if role=="frame_AB" else (0,7,2)
                mounts = yaml.safe_load((FOLDER/"working.yaml").read_bytes())["hinge"]["defaults"]
                centre = mounts["frame" if role=="frame_AB" else "door"]
                for z in (3.1,6,centre-2.5,centre-2):
                    tabs = obj.section([0,0,1],[0,0,z]).discrete
                    self.assertEqual(len(tabs),count)
                    for loop in tabs:
                        self.assertAlmostEqual(loop[:,axis].max()-loop[:,axis].min(),width,places=3)
                # At the pivot axis the clearance bore divides each tab into two walls.
                walls = obj.section([0,0,1],[0,0,centre]).discrete
                self.assertEqual(len(walls),2*count)
                for wall in walls:
                    self.assertAlmostEqual(wall[:,axis].max()-wall[:,axis].min(),(width-3.6)/2,places=3)
                for z in (.01,1.49,2.25,2.98):
                    loops = obj.section([0,0,1],[0,0,z]).discrete
                    self.assertEqual(len(loops), 27 if role=="frame_AB" else 33)
                    rim = max(loops, key=lambda p: p[:,0].max())
                    # Only the four outer-row M3 seats flare on the exposed face.
                    seats = set()
                    for loop in loops:
                        if loop is rim:
                            continue
                        bounds = loop.max(axis=0)-loop.min(axis=0)
                        centre = (loop.max(axis=0)+loop.min(axis=0))/2
                        u,v = centre[:2] if role=="door_FG" else centre[1::-1]
                        if 3.601 < bounds[0] < 6.49:
                            seats.add((round(float(u),2),round(float(v),2)))
                            depth = max(0,1.7*2.2/2.8-(3-z))
                            self.assertAlmostEqual(bounds[0],3.6+3.6*depth/1.9,places=3)
                    self.assertEqual(seats,{(u,v) for u in (-7.5,7.5) for v in (-22.5,22.5)} if z>1.7 else set())
                    # Full outer footprint on the wood side, quarter-circle roll at front.
                    for radius in (rim[:,0].max()-(22.5 if role=="frame_AB" else 15), ((rim[:,0]+rim[:,1]).max()-37.5)/math.sqrt(2)):
                        if z<1.5:
                            self.assertAlmostEqual(radius,7,places=4)
                        else:
                            self.assertAlmostEqual(math.hypot(radius-5.5,z-1.5),1.5,delta=.003)
            if role.endswith("_top"):
                for z,d in ((5.4,3.6),(6.7,3.6+3.6*(1.7*2.2/2.8-.1)/1.9)):
                    loops = obj.section([0,0,1],[0,0,z]).discrete
                    self.assertAlmostEqual(min(p[:,1].max()-p[:,1].min() for p in loops),d,places=3)
        check = json.loads((FOLDER/"fit_check.json").read_bytes())
        for name, count in (("AB", 18), ("FG", 20)):
            pattern = check["plate_patterns"][name]
            self.assertEqual(len(pattern["small"]), count)
            self.assertEqual(len(pattern["holes"]), 8 if name=="AB" else 12)
            self.assertEqual(len(pattern["corners"]), 4)
            for y in (-22.5,-7.5,7.5,22.5):
                self.assertIn([-15,y], pattern["holes"])
        self.assertGreater(check["corner_rotating_clearance"], .35)
        self.assertGreater(min(d["gap_mm"] for d in check["same_layer_minima"].values()), .5)
        self.assertGreater(check["same_layer_minima"]["EF / CDG"]["gap_mm"], .75)
        self.assertGreater(check["corner_tool_to_opposite_mount_mm"],.8)
        self.assertEqual(check["corner_cylinder_diameter"],15)
        self.assertEqual(check["flush_screw_heads"],11)
        self.assertEqual(check["flush_mounting_heads"],8)
        self.assertEqual(check["mounting_screw_length_mm"],12)
        self.assertGreater(check["closed_area_reduction_percent"], 8)
        self.assertEqual(check["closed_plan_mm"], [55.876,57.47])
        self.assertEqual(check["beam_layers_mm"],[6.8]*3)
        self.assertEqual(check["moving_stack_mm"],20.8)
        self.assertAlmostEqual(check["beam_to_corner_cylinder_mm"],4.6)
        self.assertAlmostEqual(check["stack_to_cylinder_gap"],3.2)
        self.assertAlmostEqual(check["moving_axial_play_mm"],.4)
        self.assertAlmostEqual(check["frame_axial_play_mm"],.8)
        self.assertEqual(check["screw_length_mm"],20)
        self.assertAlmostEqual(check["screw_tip_recess"],.8)
        self.assertAlmostEqual(check["frame_peg_recess"],1)
        self.assertEqual([round(v,4) for v in check["plate_patterns"]["AB"]["pins"]],[-4.2842,14.5])
        self.assertAlmostEqual(check["closed_door_gap_mm"],1.25,delta=.01)
        self.assertEqual(check["minimum_door_gap"],check["closed_door_gap_mm"])
        self.assertEqual(check["minimum_door_gap_angle_deg"],0)
        self.assertAlmostEqual(check["g_retreat_at_10_deg_mm"],check["reference_g_retreat_at_10_deg_mm"],delta=.3)
        self.assertLess(check["max_g_displacement_error_mm"],1.25)

    def test_open_scad(self):
        import trimesh
        exe = shutil.which("openscad.com") or shutil.which("openscad")
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)
            for t in (0,.25,.5):
                run = subprocess.run([exe,"--hardwarnings","-D",f"$t={t}","-o",str(dest/f"{t}.csg"),
                                      str(FOLDER/"animation.scad")],capture_output=True,text=True)
                self.assertEqual(run.returncode,0,run.stderr)
                self.assertNotIn("ERROR:",run.stderr+run.stdout)
            self.assertNotEqual((dest/"0.csg").read_bytes(),(dest/"0.5.csg").read_bytes())
            # A remote reference cube lets the CLI export a valid STL for an empty result.
            probe = dest/"probe.scad"
            probe.write_text((FOLDER/"test.scad").read_text(encoding="utf-8")+
                             "\ntranslate([150,150,0]) cube(1);\n",encoding="utf-8")
            for angle in (0, 22.5, 45, 67.5, 90):
                output = dest/f"{angle}.stl"
                run = subprocess.run([exe,"--backend=Manifold","--hardwarnings","-D",f"open_angle={angle}",
                                      "-o",str(output),str(probe)],capture_output=True,text=True)
                self.assertEqual(run.returncode,0,run.stderr)
                self.assertIn(f"angle = {angle},",run.stderr+run.stdout)
                self.assertNotIn("ERROR:",run.stderr+run.stdout)
                self.assertAlmostEqual(trimesh.load_mesh(output).volume,1,places=5)

    @unittest.skipUnless(sync_playwright, "Requires Playwright with Chromium")
    def test_offline_lab(self):
        with sync_playwright() as manager, TemporaryDirectory() as tmp:
            browser = manager.chromium.launch()
            page = browser.new_page()
            page.set_default_timeout(4500)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.context.set_offline(True)
            standalone = Path(tmp)/"Hinge Lab (offline).html"
            standalone.write_bytes(RELEASE.read_bytes())
            requests = []
            page.on("request", lambda request: requests.append(request.url))
            page.goto(standalone.as_uri())
            self.assertTrue(page.is_visible("#picture svg"))
            self.assertEqual(requests, [standalone.as_uri()])
            preview = browser.new_page(java_script_enabled=False, offline=True)
            preview.goto(standalone.as_uri())
            self.assertTrue(preview.locator("#preview img").is_visible())
            self.assertGreater(preview.locator("#preview img").evaluate("img => img.naturalWidth"), 0)
            preview.close()
            self.assertEqual(page.inner_text("#angle"), "0.0°")
            self.assertIn("1.25", page.inner_text("#stats"))
            self.assertIn("55.9 × 57.5", page.inner_text("#stats"))
            self.assertEqual(page.locator("#picture circle.clamp").count(),4)
            page.get_by_role("button", name="Clamps", exact=True).click()
            field = page.locator("#fOffset")
            head = page.locator('#picture [data-end="f"]')
            initial = head.get_attribute("cy")
            field.fill("4")
            self.assertNotEqual(initial,head.get_attribute("cy"))
            self.assertIn("lit",head.get_attribute("class"))
            page.fill("#eSetback","2")
            self.assertIn("nut pockets",page.inner_text("#status"))
            page.click("#reset")
            page.click("#motion")
            for preset in ("light", "hard", "middle", "long", "compact"):
                page.select_option("#preset", preset)
                self.assertIn("Full 90", page.inner_text("#status"))
                # Rigid lengths, signed bends and all joints checked at 181 poses.
                error = page.evaluate("""() => Math.max(...s.samples.map(p=>Math.max(
                    ...['AB','AC','BD','DE','CD','DG','EF','FG'].map(k=>
                        Math.abs(norm(sub(p[k[0]],p[k[1]]))-m[k])),
                    norm(sub(p.E,add(p.D,mul(rot(sub(p.D,p.B),-m.turn4),m.DE/m.BD)))),
                    norm(sub(p.G,add(p.D,mul(rot(sub(p.D,p.C),m.turn5),m.DG/m.CD))))
                )))""")
                self.assertLess(error, 1e-7)
                if preset == "light":
                    # Approximate G locations in guide p.2, using AB to set the scale.
                    for a, expected in ((0,(1,29)),(45,(-13,42)),(90,(-18,45))):
                        xy = page.evaluate("a=>s.get(a).G", a)
                        for x, y in zip(xy, expected):
                            self.assertAlmostEqual(x, y, delta=1)
            page.click("#play")
            page.wait_for_function("deg > 5")
            page.click("#play")
            page.locator("#ticks button").last.click()
            self.assertEqual(page.inner_text("#angle"), "90.0°")
            page.click("#plates")
            self.assertEqual(page.locator("#picture circle.access").count(), 8)
            self.assertEqual(page.locator("#picture .hex").count(), 8)
            self.assertEqual(page.locator("#picture .mount-screw").count(), 8)
            page.fill("#columns", "4")
            self.assertGreater(page.locator("#picture circle").count(), 68)
            page.click("#pivots")
            self.assertIn("20.8", page.inner_text("#stats"))
            for field in ("upper","layer","lower"):
                self.assertEqual(page.input_value("#"+field),"6.8")
            page.fill("#layer", "7.3")
            self.assertIn("Moving link must clear", page.inner_text("#status"))
            page.click("#motion")
            page.click("#reset")
            page.fill("#AC", "65")
            self.assertTrue(page.is_disabled("#play"))
            page.click("#reset")
            for key, value in dict(BD=11, DE=16, CD=8.5, EF=23).items():
                page.fill("#"+key, str(value))
            self.assertIn("overlap", page.inner_text("#status"))
            page.click("#reset")
            page.get_by_role("button",name="Clearance").click()
            page.fill("#reveal", "0.85")
            self.assertIn("0.85", page.inner_text("#stats"))
            page.locator("#ticks button").last.click()
            self.assertIn("0.85", page.inner_text("#stats"))
            self.assertNotEqual(page.inner_text("#gap"),"0.85")
            page.fill("#reveal","0.25")
            self.assertIn("Door gap below",page.inner_text("#status"))
            page.click("#reset")
            page.fill("#panel", "35")
            self.assertIn("Door gap below", page.inner_text("#status"))
            page.fill("#panel", "11")
            for key in ("save", "movie", "pattern", "csv"):
                page.click("#export")
                with page.expect_download() as pending:
                    page.click("#"+key)
                file = Path(tmp)/pending.value.suggested_filename
                pending.value.save_as(file)
                if key == "save":
                    saved = file
                    self.assertEqual(json.loads(saved.read_bytes())["values"]["panel"], 11)
                elif key == "csv":
                    self.assertEqual(len(file.read_text().splitlines()), 182)
                else:
                    ET.parse(file)
            page.click("#reset")
            page.set_input_files("#file", saved)
            page.wait_for_function("m.panel===11")
            page.set_viewport_size({"width": 390, "height": 844})
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth<=390"))
            for name in ("clearswing.svg", "oobb.svg"):
                page.goto((FOLDER/name).as_uri())
                change = page.evaluate("""() => {
                  const root=document.documentElement;
                  root.pauseAnimations();
                  const panel=root.querySelector('[data-link="FG"] rect');
                  root.setCurrentTime(0);
                  const before=panel.getCTM().a;
                  root.setCurrentTime(3.5);
                  return before-panel.getCTM().a;
                }""")
                self.assertGreater(change, 1)
            self.assertFalse(errors, errors)
            browser.close()


if __name__ == "__main__":
    unittest.main()
