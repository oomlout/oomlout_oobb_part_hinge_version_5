"""Compile the populated OOBB hinge into portable OpenSCAD views and print files."""
from pathlib import Path
import json
import shutil
import subprocess
from math import sqrt

import oobb
import opsc
import yaml

from working_hinge import get_design


def components(shape, mode="3dpr", **kwargs):
    return oobb.oobb_easy(shape=shape, type="positive", mode=mode, **kwargs)


def flatten(items):
    for item in items:
        if isinstance(item, list):
            yield from flatten(item)
        elif "objects" in item:
            yield from flatten(item["objects"])
        else:
            yield item


def module(name, items, mode="3dpr"):
    body = opsc.scad_render(opsc.opsc_get_object(items, mode=mode))
    return f"module {name}() {{\n{body}}}\n"


def primitives(model, fab):
    m = model["m"]
    if fab["overhang"] is not True:
        raise ValueError("OOBB nut pockets require overhang relief")
    # The asymmetric OOBB component provides a raw SCAD module. Embed it for offline use.
    blank = components("oobb_rounded_rectangle_rounded",
                       size=[model["AB"]["w"], model["AB"]["h"], m["plate"]],
                       radius=m["plateRadius"], radius_top=m["edgeRadius"], radius_bottom=0)
    raw = next(flatten(blank))
    args = ", ".join(f"{k}={v}" for k, v in raw["module_kwargs"].items())
    result = [raw["source"], f'module plate_blank() {{ {raw["module"]}({args}); }}']
    if model["FG"]["w"] != model["AB"]["w"]:
        door = components("oobb_rounded_rectangle_rounded",
                          size=[model["FG"]["w"], model["FG"]["h"], m["plate"]],
                          radius=m["plateRadius"], radius_top=m["edgeRadius"], radius_bottom=0)
        params = next(flatten(door))
        args = ", ".join(f"{k}={v}" for k, v in params["module_kwargs"].items())
        result.append(f'module door_blank() {{ {params["module"]}({args}); }}')
    grid = components("oobb_holes", holes="all", both_holes=True, width=m["columns"], height=m["rows"])
    for body in ("AB", "FG"):
        # Remove nested M3s and exclude only holes that would cut the ear roots.
        cuts = []
        for hole in flatten(grid):
            if hole["inclusion"] != "3dpr":
                continue
            key = "holes" if hole["r"]*2 == m["bore"] else "small"
            if hole["pos"][:2] in model[body][key]:
                cuts.append(dict(hole, type="positive"))
        expected = {(tuple(p), m[d]/2) for k,d in (("holes","bore"),("small","small")) for p in model[body][k]}
        if {(tuple(c["pos"][:2]), c["r"]) for c in cuts} != expected:
            raise ValueError("Plate pattern disagrees with OOBB both_holes")
        result.append(module("grid_"+body, cuts))
    result.append(module("unit_disc", components("oobb_cylinder", radius=1, depth=1, zz="bottom")))
    result.append(module("unit_block", components("oobb_cube", size=[1,1,1])))
    result.append(module("pin_clearance", components("oobb_hole", radius_name="m3", depth=1)))
    for name, mode, size, af, depth in (
        ("trap", "3dpr", "m3", m["trapAF"], m["trapHeight"]),
        ("nut_m3", "true", "m3", m["nutAF"], m["nutHeight"]),
        ("nut_m6", "true", "m6", m["cornerAF"], m["cornerDepth"])):
        items = components("oobb_nut", mode, radius_name=size, overhang=True, depth=depth)
        for item in flatten(items):
            if item["shape"] == "polyg":
                item["r"] = af/sqrt(3)  # Exact AF in place of rounded circumradius.
            elif item["shape"] == "cube" and item["size"][2] != fab["overhang_step_mm"]:
                raise ValueError("The OOBB bridging layer changed. Review nut insertion.")
        result.append(module(name, items, mode))
    for name, mode, head, shank, height in (
            ("seat", "3dpr", m["head"], m["small"], m["headDepth"]),
            ("screw_body", "true", m["headMetal"], m["pin"], m["headMetalDepth"])):
        items = components("oobb_screw_countersunk", mode, radius_name="m3",
                           depth=m["screwLength"], nut_include=False, overhang=True)
        # Neither the true hardware nor the printed cutter is reshaped.
        cone = next(item for item in flatten(items) if "r2" in item)
        if (cone["r1"]*2, cone["r2"]*2, cone["h"]) != (shank, head, height):
            raise ValueError(f"Review {mode} M3 head dimensions against current OOBB")
        result.append(module(name, items, mode))
    if "mountLength" in m:
        body = components("oobb_screw_countersunk", "true", radius_name="m3",
                          depth=m["mountLength"], nut_include=False, overhang=True)
        result.append(module("mount_body", body, "true"))
    return "\n".join(result)


def packing(model, pieces, space):
    """Two columns, with enough room for the widest link in each row."""
    origins = []
    y = space
    for index, piece in enumerate(pieces):
        if index % 2 == 0:
            x = space
            row_height = 0
        key = piece["body"]
        if key in ("AB", "FG"):
            w, h = model[key]["w"], model[key]["h"]
            if key == "AB":
                w, h = h, w
            left, bottom = -w/2, -h/2
        else:
            arm = model["arms"][key]
            xs, ys = zip(*arm["route"])
            r = max(arm["r"], model["m"]["neckR"])
            left, bottom = min(xs)-r, min(ys)-r
            w, h = max(xs)-left+r, max(ys)-bottom+r
        origins.append([x-left, y-bottom, 0])
        x += w+space
        row_height = max(row_height, h)
        if index % 2:
            y += row_height+space
    return origins


def compile_source(cfg, model):
    fab = cfg["fabrication"]
    pieces = list(fab["pieces"].values())
    if model["AB"]["mounting"] != model["FG"]["mounting"] or not model["AB"]["mounting"]:
        raise ValueError("Check the outer-row mounting holes on both plates")
    values = dict(model["m"], mounting=model["AB"]["mounting"], u0=model["samples"][0]["u"], u1=model["samples"][-1]["u"],
                  bed=packing(model, pieces, fab["print_spacing_mm"]),
                  corner_points=model["AB"]["corners"], explode=fab["explode_mm"],
                  teal=cfg["colors"]["teal"], black=cfg["colors"]["black"], steel=cfg["colors"]["steel"])
    for key in ("AB", "FG"):
        values["origin_"+key] = -model[key]["pins"][0]
    for key, arm in model["arms"].items():
        values["link_"+key] = [arm["pins"]+arm["clamps"], arm["route"], arm["r"], arm["clamps"]]
        if arm["clamps"]:
            values["clamp_"+key] = arm["clamps"]
    values["axes"] = [[ord(k)-ord("A") for k in piece["body"][:2]] for piece in pieces]
    values["sides"] = [{"upper":1,"lower":-1}.get(piece["side"],0) for piece in pieces]
    lines = [f'$fn={fab["scad_facets"]};']
    lines.extend(f"{key} = {json.dumps(v)};" for key,v in values.items())
    arm_names = ["link_"+p["body"] if p["body"] in model["arms"] else "undef" for p in pieces]
    lines.append("links = ["+", ".join(arm_names)+"];")
    lines.append(primitives(model, fab))
    lines.append(Path(__file__).with_name("mechanism.scad").read_text(encoding="utf-8"))
    return "\n".join(lines)


def openscad(source, target, *args):
    exe = shutil.which("openscad.com") or shutil.which("openscad")
    options = ["--export-format", "binstl"] if target.suffix == ".stl" else []
    run = subprocess.run([exe, "--backend=Manifold", "--hardwarnings", *options, *args,
                          "-o", str(target), str(source)], stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True)
    if run.returncode or "ERROR:" in run.stdout or "WARNING:" in run.stdout:
        raise RuntimeError(f"{source.name}\n{run.stdout}")
    return run.stdout


def build_hinge(part, **kwargs):
    generate_stl = kwargs.get("generate_stl", True)
    folder = Path(__file__).resolve().parents[1]/"parts"/part["id"]
    opposed = part["oobb_details"]["hinge"].get("mechanism") == "opposed_four_bar"
    if opposed:
        from hinge.fold import design, compile_fold
        cfg, model = design(part)
        source = compile_fold(cfg, model)
        origins = model["origins"]
    else:
        cfg, model, _, _ = get_design(part)
        source = compile_source(cfg, model)
        fab = cfg["fabrication"]
        origins = packing(model, list(fab["pieces"].values()), fab["print_spacing_mm"])
    pieces = [p["role"] for p in part["oobb_details"]["hinge_pieces"]]
    views = {"3dpr": "for (i=[0:len(bed)-1]) translate(bed[i]) printable(i);",
             "assembled": "assembly(open_angle);", "exploded": "assembly(open_angle,explode);",
             "clearance": "assembly(open_angle,0,true); color([1,0.65,0,0.32]) access(pose(open_angle),clearancePreviewLength);",
             "animation": "assembly(45*(1-cos(360*$t)));", "test": "check_fit(open_angle,contact_relief);"}
    if opposed:
        views["clearance"] = "assembly(open_angle,0,true); color([1,0.65,0,0.32]) access(open_angle);"
    for index, role in enumerate(pieces):
        views[role] = f"printable({index});"
    for name, call in views.items():
        path = folder/(name+".scad")
        header = f"// {part['id']}  |  {name}  |  mm\n"
        if name == "animation":
            header += "// View > Animate, 24 FPS, 144 steps. One cycle opens and closes.\n"
        if name == "test":
            header += "// F5 shows transparent context. F6 leaves only collisions. Empty means clear.\n"
            header += "// Separate touching hardware faces by this many mm for display only.\ncontact_relief = 0.01;\n"
        if name in ("test", "assembled", "exploded", "clearance"):
            header += f'open_angle = {cfg["initial_angle"]}; // [0:0.5:90]\n'
        path.write_text(header+"/* [Hidden] */\n"+source+"\n"+call+"\n", encoding="utf-8")
        if generate_stl and (name == "3dpr" or name in pieces):
            openscad(path, path.with_suffix(".stl"))
    with (folder/"plates.yaml").open("w", encoding="utf-8") as stream:
        yaml.safe_dump({"plate_3dpr_contents": part["plate_3dpr_contents"],
                        "origins_mm": dict(zip(pieces, origins, strict=True))}, stream, sort_keys=False)
    if generate_stl:
        leaf = folder.parents[1]/"navigation_oobb"
        for i in range(4,8):
            leaf /= part[f"taxonomy_{i}"]
        leaf.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(folder/"3dpr.stl", leaf/"3dpr.stl")
        (leaf/"oomp_id.txt").write_text(part["id"]+"\n", encoding="utf-8")
        (leaf/"README.md").write_text(
            f"# {part['title']}\n\n[Part and assembly guide](../../../../../parts/{part['id']}/README.md)"
            f" · [Print layout STL](3dpr.stl)\n\nOOMP ID `{part['id']}`\n", encoding="utf-8")
    print(f"Built OpenSCAD views for {part['id']}")
