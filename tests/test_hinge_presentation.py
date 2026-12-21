"""Check the files shipped with the two installation views."""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

from PIL import Image
import yaml

ROOT = Path(__file__).resolve().parents[1]


class PresentationTests(unittest.TestCase):
    def test_images_and_attribution(self):
        hero = ROOT / "presentation/images/image_main"
        for name, size in (("readme", (960, 600)), ("catalogue", (560, 420)), ("thumbnail", (280, 210))):
            with Image.open(hero / (name + ".jpg")) as image:
                self.assertEqual(image.size, size)
                image.verify()
        self.assertGreater((ROOT / "presentation/hinges.blend").stat().st_size, 0)
        for path in (ROOT / "parts").glob("oobb_part_hinge_*/working.yaml"):
            record = yaml.safe_load(path.read_bytes())
            credit = record["oobb_details"]["hinge"]["credit"]
            with Image.open(path.with_name("installed.jpg")) as image:
                self.assertEqual(image.size, (2400, 1500))
                image.verify()
            for folder in (path.parent, ROOT):
                for name in ("README.md", "README_AI.md"):
                    page = (folder / name).read_text("utf8")
                    for value in ("page", "creator", "guide_author"):
                        self.assertIn(credit[value], page)
                    self.assertEqual(set(re.findall(r'https://www\.printables\.com/[^)\s]+', page)),
                                     {credit["page"]})
                    self.assertIn("presentation/hinges.blend", page)
            human = path.with_name("README.md").read_text("utf8")
            for piece in record["hinge_pieces"]:
                for ext in ("png", "stl"):
                    self.assertIn(piece["role"] + "." + ext, human)
                for ext in ("stl", "scad"):
                    self.assertNotIn("](" + piece["role"] + "." + ext + ")", human)
                    self.assertTrue(path.with_name(piece["role"] + "." + ext).is_file())

    def test_local_links(self):
        pages = list(ROOT.glob("README*.md"))
        pages.extend((ROOT / "parts").glob("oobb_part_hinge_*/README*.md"))
        for page in pages:
            for url in re.findall(r'(?:\]\(|src=")([^")]+)', page.read_text("utf8")):
                if not url.startswith(("https://", "http://", "#")):
                    self.assertTrue((page.parent / unquote(url.split("#")[0])).exists(), (page, url))
