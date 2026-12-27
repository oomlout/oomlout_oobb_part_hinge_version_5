"""Generate cumulative OOBB hinge assembly books from the exported solids."""
from collections import Counter
from copy import deepcopy
from fnmatch import fnmatchcase
from hashlib import sha256
from pathlib import Path
import json
import shutil
import yaml

from helper.blender import pipeline
from hinge import cad
from oomp_labels import printed_codes
from working_lifestyle import installation

ROOT = Path(__file__).resolve().parent


def digest(path):
    raw = path.read_bytes()
    if path.suffix in {".yaml", ".scad", ".json"}:
        raw = raw.replace(b"\r\n", b"\n")
    return sha256(raw).hexdigest()


def inventory(record, setup, folder, raw):
    book = record["oobb_details"]["assembly_book"]
    parts = {}
    instances = {}
    for piece in record["hinge_pieces"]:
        key = piece["role"]
        index = piece["index"]
        label, phrase = printed_codes(record)
        parts[key] = dict(key=key, id=f"{folder.name}_{index}", name=key.replace("_", " "),
                          identity_source=f"{book['project_url']}/tree/main/parts/{folder.name}/part_{index}",
                          source=key+".stl", md5=record["md5"], md5_6_alpha=f"{label}_{index}",
                          bip39=f"{phrase}_{index}", index=index)
        shutil.copyfile(folder/(key+".png"), raw/f"part_{key}.png")
    for key, hardware in book["hardware"].items():
        label, phrase = printed_codes(hardware)
        parts[key] = dict(key=key, id=hardware["id"], name=hardware["name"], source=hardware["source"],
                          identity_source=hardware["identity_source"], md5=hardware["md5"], md5_6_alpha=label, bip39=phrase)
    for name in setup["objects"]:
        if name in parts:
            key = name
        elif name.startswith(("captive_", "nut_")):
            key = "nut"
        elif name.startswith(("mount_", "screw_")):
            key = "short" if setup["fold"] or name.startswith("mount_") else "long"
        else:
            raise ValueError(name)
        instances[name] = key
    for key, item in parts.items():
        item["quantity"] = list(instances.values()).count(key)
        assert item["quantity"] > 0
    return parts, instances


def expand(book, instances):
    steps = []
    seen = []
    for number, spec in enumerate(book["steps"], 1):
        step = deepcopy(spec)
        added = []
        for pattern in step.pop("add"):
            hits = [key for key in instances if fnmatchcase(key, pattern)]
            if not hits or set(hits).intersection(seen + added):
                raise ValueError((number, pattern))
            added.extend(hits)
        seen.extend(added)
        moves = {}
        for pattern, delta in step.pop("move", {}).items():
            hits = [name for name in added if fnmatchcase(name, pattern)]
            if not hits:
                raise ValueError(pattern)
            for name in hits:
                moves[name] = [round(x*book["style"]["explode_factor"], 5) for x in delta]
        for previous, delta in step.pop("stage_groups", {}).items():
            for name in steps[previous-1]["add"]:
                moves[name] = [round(x*book["style"]["explode_factor"], 5) for x in delta]
        counts = Counter(instances[name] for name in added)
        assert 1 <= len(counts) <= 4
        step.update(number=number, add=added, move=moves, inventory=dict(counts), visible=seen.copy())
        steps.append(step)
    if set(seen) != set(instances):
        raise ValueError(set(instances).difference(seen))
    return steps


def prepare(folder, **kwargs):
    record = yaml.safe_load((folder/"working.yaml").read_bytes())
    book = deepcopy(record["oobb_details"]["assembly_book"])
    output = folder/"assembly"
    raw = output/"render/raw"
    raw.mkdir(parents=True, exist_ok=True)
    stage = ROOT/"build/assembly"/folder.name
    setup = installation(record, folder, stage)
    parts, instances = inventory(record, setup, folder, raw)
    steps = expand(book, instances)
    inputs = [folder/(k+".stl") for k in parts if "index" in parts[k]]
    inputs.append(folder / "pieces.json")
    for item in record["printed_pieces"]:
        indexed = folder / f"part_{item['index']}" / "3dpr.stl"
        if digest(indexed) != digest(folder / (item["role"] + ".stl")):
            raise ValueError(f"Refresh the indexed piece {indexed} before generating instructions")
        inputs.append(indexed)
    inputs.extend([folder/"assembled.scad", folder/"working.yaml"])
    data = dict(book=book, style=book["style"], steps=steps, parts=parts, instances=instances,
                configuration_title=book["cover_title"], physical_item_count=len(instances),
                input_sha256={p.relative_to(folder).as_posix():digest(p) for p in inputs}, angle=setup["angle"])
    book.pop("steps")
    jobs = []
    def render(name, objects, eye, size, save=False):
        view = pipeline.recipe("blender",dict(helper="blender/printed", eye=eye, margin=1.045, transparent=True))
        jobs.append((raw, dict(objects=objects, views={name:view}, width=size, height=size,
                               samples=14, bevel_mm=.055, save_scene=save)))

    stocks = cad.hardware_stocks(folder, modules=("screw", "captive") if setup["fold"]
                                 else ("screw", "captive", "mount_screw"))
    for key in book["hardware"]:
        source = "captive" if key == "nut" else ("mount_screw" if key == "short" and not setup["fold"] else "screw")
        path = stage/(key+".stl")
        cad.mesh(stocks[source]).export(path)
        render("part_"+key, [pipeline.instance(path=path, material="steel", rotation_deg=[0,62,0])],
               [1,-1,.84], 480)
    for step in steps + [dict(number=0, visible=list(instances), move={})]:
        objects = []
        for key in step["visible"]:
            path = stage/(key+".stl")
            if key in step.get("cut", []):
                solid = cad.load_solid(path)
                z = solid.bounding_box()[2]+book["pause_mm"]
                path = stage/(key+"_pause.stl")
                cad.mesh(solid.trim_by_plane((0,0,-1), -z)).export(path)
            objects.append(pipeline.instance(path=path, material=setup["objects"][key],
                                             position_mm=step["move"].get(key,[0,0,0])))
        n = step["number"]
        render(f"step_{n:02d}" if n else "complete", objects, step.get("eye", book["eye"]),
               1150 if n else 1800, save=not n)
    # Only reuse unchanged views. The digest includes all mesh bytes, camera,
    # lighting, material and instance transforms, and the Blender worker itself.
    cache = stage/"render_hashes.json"
    prior = json.loads(cache.read_bytes()) if cache.is_file() else {}
    keys = {}
    pending = []
    for destination, job in jobs:
        name = next(iter(job["views"]))
        key = sha256(json.dumps(job, sort_keys=True).encode())
        key.update(pipeline.WORKER.read_bytes())
        for obj in job["objects"]:
            key.update(Path(obj["path"]).read_bytes())
        keys[name] = key.hexdigest()
        if (prior.get(name) != keys[name] or not (destination/(name+".png")).is_file()
                or (job["save_scene"] and not (destination/"working.blend").is_file())):
            pending.append((destination, job))
    pipeline.render(pending, root=ROOT)
    cache.write_text(json.dumps(keys, indent=2), "utf8")
    return output, data


def main(**kwargs):
    selected = kwargs.get("filter", "")
    for folder in sorted((ROOT/"parts").glob("oobb_part_hinge_*"), reverse=True):
        if selected in folder.name:
            output, data = prepare(folder, **kwargs)
            if not kwargs.get("render_only", False):
                from hinge.book import publish
                publish(output, data)


if __name__ == "__main__":
    main()
