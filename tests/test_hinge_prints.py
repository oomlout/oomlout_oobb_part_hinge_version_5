"""Check the individual files, assembly inventories and editable printer projects together."""
import csv
import hashlib
import json
from pathlib import Path
import re
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
import trimesh
import yaml


ROOT = Path(__file__).resolve().parents[1]
KITS = sorted((ROOT / "parts").glob("oobb_part_hinge_*"), reverse=True)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def meta(node, key):
    return node.find(f"metadata[@key='{key}']").get("value")


class HingePrintTests(unittest.TestCase):
    def test_piece_files(self):
        for folder in KITS:
            rows = json.loads((folder / "pieces.json").read_bytes())
            with (folder / "assembly/parts.csv").open(encoding="utf-8") as stream:
                inventory = {row["key"]: row for row in csv.DictReader(stream) if row["index"]}
            source = yaml.safe_load((ROOT / "config/part_details" / folder.name / "working.yaml").read_bytes())
            specs = source["printed_pieces"]
            for parent in (folder, ROOT / "parts_source" / folder.name):
                record = yaml.safe_load((parent / "working.yaml").read_bytes())
                self.assertEqual(record["printed_pieces"], specs)
                self.assertEqual(record["oobb_details"]["printed_pieces"], specs)
            self.assertEqual(set(inventory), {p["role"] for p in specs})
            self.assertEqual(len(rows), len(list(folder.glob("part_*/piece.yaml"))))
            for row, spec in zip(rows, specs, strict=True):
                leaf = folder / f"part_{spec['index']}"
                role = spec["role"]
                self.assertEqual(row, yaml.safe_load((leaf / "piece.yaml").read_bytes()))
                self.assertEqual((row["parent"], row["role"], row["folder"]), (folder.name, role, leaf.name))
                self.assertEqual(inventory[role]["quantity"], "1")
                self.assertEqual(inventory[role]["index"], str(spec["index"]))
                self.assertTrue(inventory[role]["identity_source"].endswith(f"/{folder.name}/{leaf.name}"))
                for ext in ("scad", "stl", "png"):
                    self.assertEqual(digest(leaf / f"3dpr.{ext}"), digest(folder / f"{role}.{ext}"))
                self.assertEqual(row["stl_sha256"], digest(leaf / "3dpr.stl"))

    def test_projects(self):
        self.check_project(ROOT / "output/main", KITS)
        for folder in KITS:
            self.check_project(folder / "p1s", [folder])

    def check_project(self, directory, kits):
        index = yaml.safe_load((directory / "plates.yaml").read_bytes())
        volume, = index["files"]
        project = directory / volume["file"]
        self.assertEqual(volume["sha256"], digest(project))
        with ZipFile(project) as archive:
            model = archive.read("3D/3dmodel.model")
            config = ET.fromstring(archive.read("Metadata/model_settings.config"))
        meshes = re.findall(rb"<mesh>(.*?)</mesh>", model, re.S)
        build = ET.fromstring(model).findall("{*}build/{*}item")
        objects = {obj.get("id"): obj for obj in config.findall("object")}
        i = 0
        for n, (folder, row, plate) in enumerate(zip(kits, volume["plates"], config.findall("plate"), strict=True)):
            self.assertEqual(row["part_id"], folder.name)
            self.assertEqual(meta(plate, "plater_name"), row["name"])
            self.assertEqual(row["plate"], n + 1)
            six = "six_bar" in folder.name
            self.assertEqual(row.get("pause_after_mm"), 4.4 if six else None)
            self.assertEqual(row["supports_enabled"], not six)
            pieces = json.loads((folder / "pieces.json").read_bytes())
            self.assertEqual(row["printed_pieces"], len(pieces))
            if index.get("slice_validation"):
                result, = index["slice_validation"]
                self.assertEqual(result["sha256"], digest(project))
                check = result["plates"][n]
                self.assertEqual(check["objects"], len(pieces))
                self.assertFalse(check["warnings"])
                self.assertEqual(check["pause_after_mm"], [4.4] if six else [])
            offsets = []
            for piece, instance, source, sha in zip(pieces, plate.findall("model_instance"),
                                                    row["source_stls"], row["source_sha256"], strict=True):
                key = meta(instance, "object_id")
                self.assertEqual(build[i].get("objectid"), key)
                self.assertEqual(meta(objects[key], "name"), piece["role"])
                self.assertEqual(meta(objects[key], "enable_support"), "0" if six else "1")
                self.assertEqual(meta(objects[key], "extruder"), str(piece["slot"]))
                self.assertEqual(ROOT / source, folder / piece["folder"] / "3dpr.stl")
                self.assertEqual(sha, digest(ROOT / source))
                mesh = trimesh.load_mesh(ROOT / source)
                vertices = np.array(re.findall(rb'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', meshes[i]), float)
                faces = np.array(re.findall(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', meshes[i]), int)
                np.testing.assert_allclose(vertices, mesh.vertices - mesh.bounds[0], rtol=0, atol=.00001)
                np.testing.assert_array_equal(faces, mesh.faces)
                transform = list(map(float, build[i].get("transform").split()))
                self.assertEqual(transform[:9], [1, 0, 0, 0, 1, 0, 0, 0, 1])
                self.assertEqual(transform[11], 0)
                offsets.append(np.array(transform[9:]) - mesh.bounds[0] - piece["origin_mm"])
                i += 1
            self.assertTrue(np.allclose(offsets, offsets[0], atol=.00001, rtol=0))
        self.assertEqual(i, len(build))
        self.assertEqual(i, len(meshes))
