"""Exercise generated FoldFlat files without importing a project installation."""
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET

import trimesh
import yaml
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
ID = "oobb_part_hinge_concealed_four_bar_opposed_3_width_4_height_3_depth"
FOLDER = ROOT/"parts"/ID
CHECK = json.loads((FOLDER/"fit_check.json").read_bytes())


class FoldFlatTests(unittest.TestCase):
    def test_source_and_lab(self):
        definition = yaml.safe_load((ROOT/"config/part_details"/ID/"working.yaml").read_bytes())
        for stage in ("parts_source","parts"):
            part = yaml.safe_load((ROOT/stage/ID/"working.yaml").read_bytes())
            self.assertEqual(part["hinge"],definition["hinge"])
            self.assertEqual(part["oobb_details"]["hinge"],definition["hinge"])
            self.assertEqual(part["oobb_details"]["hinge_pieces"],part["hinge_pieces"])
            self.assertEqual([p["index"] for p in part["hinge_pieces"]],[1,2,3,4])
        self.assertEqual((FOLDER/"hinge.html").read_bytes(),(ROOT/"fold_flat_lab.html").read_bytes())
        self.assertGreater(len(ET.parse(FOLDER/"oobb.svg").findall(".//{*}animateTransform")),2)
        self.assertEqual(len(ET.parse(FOLDER/"plates.svg").findall(".//{*}circle")),52)
        self.assertIn("M3×12",(FOLDER/"README.md").read_text("utf8"))
        self.assertNotIn("EF cheeks",(FOLDER/"README.md").read_text("utf8"))

    def test_volumes_and_holes(self):
        packed = trimesh.load_mesh(FOLDER/"3dpr.stl").split(only_watertight=False)
        self.assertEqual(len(packed),4)
        self.assertTrue(all(obj.is_volume for obj in packed))
        scene = trimesh.load_scene(FOLDER/"working.3mf")
        self.assertEqual(set(scene.geometry),{"arm_AF","arm_BG","back_AB","door_FG"})
        self.assertEqual(len(trimesh.load_scene(FOLDER/"assembly.glb").geometry),20)
        for name,body in scene.geometry.items():
            mesh = trimesh.load_mesh(FOLDER/(name+".stl"))
            self.assertTrue(mesh.is_volume and body.is_volume)
            self.assertAlmostEqual(mesh.bounds[0,2],0,places=5)
            self.assertAlmostEqual(mesh.volume,body.volume,delta=.01)
            self.assertEqual(len(mesh.split(only_watertight=False)),1)
            if name.startswith("arm_"):
                self.assertAlmostEqual(mesh.extents[2],4.2,places=4)
                loops = mesh.section([0,0,1],[0,0,2]).discrete
                self.assertEqual(len(loops),3)
                for d in sorted(p[:,1].max()-p[:,1].min() for p in loops)[:2]:
                    self.assertAlmostEqual(d,3.6,places=3)
            else:
                layout = CHECK["plate_patterns"][name[-2:]]
                self.assertEqual(len(layout["corners"]),4)
                self.assertEqual(len(layout["holes"]),10)
                self.assertEqual(len(layout["small"]),15 if name=="back_AB" else 17)
                # The full set of drilled openings must survive the union of the forks.
                for z in (.05,2.9):
                    loops = mesh.section([0,0,1],[0,0,z]).discrete
                    self.assertEqual(len(loops),1+len(layout["holes"])+len(layout["small"]))
                    for key in ("holes","small"):
                        for u,v in layout[key]:
                            loop = min(loops,key=lambda p:abs(p[:,0].min()+p[:,0].max()-2*u)
                                       +abs(p[:,1].min()+p[:,1].max()-2*v))
                            diameter = loop[:,0].max()-loop[:,0].min()
                            if key=="holes":
                                self.assertAlmostEqual(diameter,6.5,places=3)
                            elif z<1:
                                self.assertAlmostEqual(diameter,3.6,places=3)
                            else:
                                self.assertGreater(diameter,5.8)

    def test_travel(self):
        self.assertLess(CHECK["peak_print_overlap_mm3"],.0001)
        self.assertGreater(min(CHECK["stop_overlap_one_degree_beyond_mm3"]),.1)
        self.assertLess(CHECK["max_scad_difference_mm"],.0001)
        self.assertEqual(CHECK["sample_count"],181)
        self.assertEqual(CHECK["panel_sample_count"],9001)
        self.assertGreater(min(CHECK["side_clearances_mm"]),.25)
        self.assertGreater(CHECK["moving_x_mm"][0],0)
        self.assertLess(CHECK["moving_x_mm"][1],44)
        self.assertEqual(CHECK["corner_cylinder_diameter"],15)
        self.assertGreater(CHECK["corner_axial_margin_mm"],.8)
        self.assertGreater(CHECK["tool_to_opposite_mm"],3.9)
        exe = shutil.which("openscad.com") or shutil.which("openscad")
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)
            for name in ("animation","assembled","clearance","exploded"):
                subprocess.run([exe,"--hardwarnings","-o",str(dest/(name+".csg")),str(FOLDER/(name+".scad"))],
                               check=True,capture_output=True)
            probe = dest/"probe.scad"
            probe.write_text((FOLDER/"test.scad").read_text("utf8")+
                             "\ntranslate([150,150,0])cube(1);\n",encoding="utf8")
            for angle in (0,8.6,30,45,60,90):
                output = dest/f"test_{angle}.stl"
                run = subprocess.run([exe,"--backend=Manifold","--hardwarnings","-D",f"open_angle={angle}",
                                      "-o",str(output),str(probe)],capture_output=True,text=True)
                self.assertEqual(run.returncode,0,run.stderr)
                self.assertNotIn("ERROR:",run.stderr)
                self.assertAlmostEqual(trimesh.load_mesh(output).volume,1,delta=.0001)

    def test_offline(self):
        with sync_playwright() as pw, TemporaryDirectory() as tmp:
            pagefile = Path(tmp)/"FoldFlat 90.html"
            shutil.copyfile(FOLDER/"hinge.html",pagefile)
            browser = pw.chromium.launch()
            page = browser.new_page(offline=True)
            errors = []
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(pagefile.as_uri())
            self.assertEqual(page.inner_text("#min"),"0.28 mm")
            page.click("#play")
            page.wait_for_function("a>2",timeout=3500)
            page.click("#play")
            page.fill("#reveal","1.75")
            self.assertEqual(page.inner_text("#min"),"0.78 mm")
            page.fill("#doorDepth","18")
            self.assertIn("meets",page.inner_text("#notice"))
            page.click("#reset")
            page.click("#pattern")
            self.assertEqual(page.locator("#art circle").count(),60)
            page.click("#preview")
            self.assertTrue(page.locator("#art img").evaluate("el=>el.naturalWidth>0"))
            page.click("#motion")
            for name in ("save","cut"):
                with page.expect_download() as d:
                    page.click("#"+name)
                ET.parse(d.value.path())
            page.set_viewport_size({"width":390,"height":850})
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth<=390"))
            self.assertFalse(errors,errors)
            browser.close()


if __name__=="__main__":
    unittest.main()
