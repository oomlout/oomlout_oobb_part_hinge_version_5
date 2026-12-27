"""Audit the two production books and exercise the standalone viewer in Chromium."""
from base64 import b64decode
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import unittest

import fitz
from playwright.sync_api import sync_playwright
import yaml

ROOT = Path(__file__).resolve().parents[1]
KITS = sorted((ROOT/"parts").glob("oobb_part_hinge_*"))


class BookTests(unittest.TestCase):
    def test_inventories_and_pages(self):
        self.assertEqual(len(KITS), 2)
        for folder in KITS:
            dest = folder/"assembly"
            manifest = json.loads((dest/"assembly_manifest.json").read_bytes())
            report = json.loads((dest/"validation.json").read_bytes())
            source = yaml.safe_load((ROOT/"config/part_details"/folder.name/"working.yaml").read_bytes())
            self.assertEqual(source["hinge"]["assembly_book"]["steps"],
                             yaml.safe_load((folder/"working.yaml").read_bytes())["oobb_details"]["assembly_book"]["steps"])
            for name, digest in manifest["input_sha256"].items():
                raw = (folder/name).read_bytes()
                if name.endswith((".yaml", ".scad", ".json")):
                    raw = raw.replace(b"\r\n", b"\n")
                self.assertEqual(sha256(raw).hexdigest(), digest)
            six = "six_bar" in folder.name
            self.assertEqual(len(manifest["steps"]), 12 if six else 8)
            self.assertEqual(len(manifest["instances"]), 38 if six else 20)
            self.assertEqual(manifest["parts"]["nut"]["bip39"], "nasty_dog_guess_horse")
            visible = []
            for step in manifest["steps"]:
                self.assertFalse(set(visible).intersection(step["add"]))
                visible.extend(step["add"])
                self.assertEqual(step["visible"], visible)
                self.assertTrue((dest/"cards"/f"step_{step['number']:02d}.png").exists())
            self.assertCountEqual(visible, manifest["instances"].keys())
            self.assertEqual(Counter(manifest["instances"].values()),
                             {key:p["quantity"] for key,p in manifest["parts"].items()})
            html = (dest/"assembly_instructions.html").read_text("utf8")
            payload = json.loads(re.search(r'application/json">(.+?)</script>', html).group(1))
            self.assertEqual([item["name"] for item in payload["downloads"]], ["assembly_instructions.pdf", "parts.csv"])
            for item in payload["downloads"]:
                self.assertEqual(b64decode(item["base64"]), (dest/item["name"]).read_bytes())
            self.assertEqual(payload["start"], "page-01")
            self.assertEqual(sha256(html.encode()).hexdigest(), report["html_sha256"])
            with fitz.open(dest/"assembly_instructions.pdf") as pdf:
                self.assertEqual(len(pdf), 8)
                for i, (slide, page) in enumerate(zip(payload["slides"], pdf, strict=True), 1):
                    self.assertEqual([a["uri"] for a in page.get_links()], [b["url"] for b in slide["links"]])
                    image = b64decode(payload["images"][slide["image"]].split(",")[1])
                    self.assertEqual(image, (dest/"pages"/f"page_{i:02d}.png").read_bytes())
                    self.assertEqual(slide["kind"], manifest["book_pages"][i-1]["kind"])
                    self.assertGreater(page.rect.width, page.rect.height)

    def test_offline_viewer(self):
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for folder in KITS:
                page = browser.new_page()
                page.context.set_offline(True)
                url = (folder/"assembly/assembly_instructions.html").as_uri()
                page.goto(url)
                self.assertEqual(page.input_value("#jump"), "page-01")
                self.assertTrue(page.is_disabled("#previous"))
                page.keyboard.press("ArrowRight")
                self.assertEqual(page.input_value("#jump"), "page-02")
                page.click("#next")
                self.assertEqual(page.input_value("#jump"), "page-03")
                self.assertTrue(page.locator("#page").evaluate("el=>el.naturalWidth>1000"))
                page.select_option("#jump","page-04")
                self.assertEqual(page.locator("#jump option:checked").inner_text(), "Steps 1-4")
                page.set_viewport_size({"width":390,"height":760})
                page.click("#zoom")
                self.assertEqual(page.get_attribute("#zoom","aria-pressed"),"true")
                page.click("#zoom")
                page.keyboard.press("End")
                self.assertTrue(page.is_disabled("#next"))
                page.keyboard.press("Home")
                self.assertEqual(page.input_value("#jump"), "page-01")
                printed = page.pdf(prefer_css_page_size=True, print_background=True)
                with fitz.open(stream=printed, filetype="pdf") as doc:
                    self.assertEqual(len(doc),8)
                    self.assertTrue(all(abs(p.rect.width-842)<2 and abs(p.rect.height-595)<2 for p in doc))
                page.close()
            browser.close()
