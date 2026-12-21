"""Extract ClearSwing pivot centres, mount pitches and link outlines from Bambu 3MFs."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
from shapely.geometry import Polygon
import trimesh
import yaml


def objects(path):
    with ZipFile(path) as archive:
        settings = ET.fromstring(archive.read("Metadata/model_settings.config"))
        for name in sorted(archive.namelist()):
            if not name.startswith("3D/Objects/") or not name.endswith(".model"):
                continue
            model = ET.fromstring(archive.read(name))
            assert model.get("unit") == "millimeter"
            obj = model.find(".//{*}object")
            meta = settings.find(f".//part[@id='{obj.get('id')}']")
            offset = [float(meta.find(f"metadata[@key='source_offset_{a}']").get("value"))
                      for a in "xyz"]
            points = [[float(v.get(a)) for a in "xyz"] for v in obj.iterfind(".//{*}vertex")]
            faces = [[int(t.get(a)) for a in ("v1", "v2", "v3")] for t in obj.iterfind(".//{*}triangle")]
            key = Path(name).stem.split(".")[0].replace("Петля", "").replace("_низ", "b")
            yield key if key[0].isdigit() else "back", trimesh.Trimesh(np.array(points)+offset, faces)


def section(mesh, axis, height):
    normal = np.eye(3)[axis]
    cut = mesh.section(plane_normal=normal, plane_origin=normal * height)
    loops = [Polygon(np.delete(d, axis, axis=1)) for d in cut.discrete if len(d) > 3]
    return sorted(loops, key=lambda p: -p.area)


def bounds(poly):
    low, high = np.array(poly.bounds).reshape(2, 2)
    return (low+high)/2, high-low


def measure(path, options):
    meshes = dict(objects(path))
    spec = options["section_mm"]
    record = {"sha256": sha256(path.read_bytes()).hexdigest()}
    record["extents_xyz"] = {k: m.extents.round(4).tolist() for k, m in meshes.items()}
    thickness = meshes["4"].extents[1]
    record["pin_diameters"] = {}
    pivots, outlines = {}, {}
    for key, mesh in meshes.items():
        if key == "back":
            continue
        cuts = [0] if key != "1" else [-thickness/2-spec["ear"], thickness/2+spec["ear"]]
        for h in cuts:
            outer, *holes = section(mesh, 1, h)
            circles = []
            for hole in holes:
                centre, span = bounds(hole)
                radii = np.linalg.norm(np.array(hole.exterior.coords)-centre, axis=1)
                if np.ptp(radii) < .01:
                    circles.append((*centre, max(span)))
            circles.sort(reverse=key in ("4", "5", "5b"))
            assert len(circles) == (3 if key[0] in "45" else 2), (key, circles)
            coords = np.array(circles)[:, :2]
            assert np.allclose(coords, pivots.get(key[0], coords), atol=.001)
            pivots[key[0]] = coords
            assert np.ptp(np.array(circles)[:, 2]) < .001
            record["pin_diameters"].setdefault(key, []).append(round(float(circles[0][2]), 3))
            if key in ("3", "4", "5", "6"):
                outlines[key] = np.array(outer.simplify(.045).exterior.coords)[:-1].round(3).tolist()
    record["mounts"] = {}
    for key, axis, h in [("1", 2, spec["slot_z"]), ("2", 2, spec["hole_z"]), ("back", 1, spec["backing_y"])]:
        _, *holes = section(meshes[key], axis, h)
        boxes = sorted((bounds(p) for p in holes if key != "back" or abs(bounds(p)[1][0]-bounds(p)[1][1]) < .01), key=lambda pair: pair[0][1])
        assert len(boxes) == 2, (key, boxes)
        record["mounts"][key] = dict(centres=[c.round(4).tolist() for c, _ in boxes],
                                      size=boxes[0][1].round(4).tolist(),
                                      pitch=round(float(boxes[1][0][1]-boxes[0][0][1]), 4))
    centres = {}
    lengths = {}
    for key, points in pivots.items():
        labels = options["topology"][{"1": "frame", "2": "door"}.get(key, key)]
        centres[labels] = points.round(4).tolist()
        vec = np.diff(points, axis=0)
        for i, d in enumerate(vec):
            lengths[labels[i:i+2]] = round(math.hypot(*d), 4)
        if len(vec) == 2:
            lengths["turn"+key] = round(math.degrees(math.atan2(np.linalg.det(vec), vec[0]@vec[1])), 4)
    return record, centres, lengths, outlines


def main(**kwargs):
    source = kwargs.get("source")
    if source is None:
        sources = [p for p in Path("config/part_details").glob("*hinge*/working.yaml")
                   if yaml.safe_load(p.read_bytes()).get("hinge", {}).get("archives")]
        if len(sources) != 1:
            raise ValueError("Specify --source with the ClearSwing part definition")
        source = sources[0]
    write = kwargs.get("write", False)
    data = source.read_text(encoding="utf-8")
    opts = yaml.safe_load(data)["hinge"]
    measured = {}
    for name, path in opts["archives"].items():
        if not Path(path).is_file():
            raise FileNotFoundError(f"Place the {name} archive from {opts['reference']} at {path}")
        record, centres, lengths, outlines = measure(Path(path), opts)
        if not measured:
            baseline, profiles, reference = centres, outlines, lengths
        for key, points in centres.items():
            assert np.allclose(points, baseline[key], atol=.001)
        measured[name] = record
    # Inline JSON is also YAML. Keep the source compact and all hand-written notes intact.
    block = {"mesh_sets": measured, "centres_xz": baseline, "reference_core": reference,
             "profiles_xz": profiles}
    if write:
        marker = "  # Measured below by hinge/measure.py\n"
        start, sep, rest = data.partition(marker)
        assert sep and (not rest.strip() or "  # End measurements" in rest)
        tail = rest.partition("  # End measurements")[2]
        lines = []
        for k, values in block.items():
            lines.append("  "+k+":")
            for label, v in values.items():
                lines.append("    "+json.dumps(label)+": "+json.dumps(v, separators=(",", ":")))
        source.write_text(start+marker+"\n".join(lines)+"\n  # End measurements"+(tail or "\n"), encoding="utf-8")
    else:
        for key, value in block.items():
            assert opts[key] == value, f"Check {key} before updating the definition"
    print(reference)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Part definition with ClearSwing archive paths")
    parser.add_argument("--write", action="store_true", help="Refresh the measurement block")
    main(**vars(parser.parse_args()))
