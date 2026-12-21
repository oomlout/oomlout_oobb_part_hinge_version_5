"""Reassemble both hinge kits from the production meshes and render their installations."""
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

import yaml
from hinge import cad, fold
from working_hinge import get_design


def installation(record, folder, staging):
    cfg = record["oobb_details"]["hinge"]
    setup = dict(cfg["installation"])
    angle = setup["angle"]
    installed = {}
    if cfg.get("mechanism") == "opposed_four_bar":
        _, model = fold.design(record)
        m = model["m"]
        pose = fold.solve(m,angle)
        local = fold.local_prints(model, {
            p["body"]:cad.load_solid(folder/(p["role"]+".stl")) for p in record["hinge_pieces"]})
        for piece in record["hinge_pieces"]:
            key = piece["body"]
            installed[piece["role"]] = fold.place(local[key],key,pose)
        stocks = cad.hardware_stocks(folder)
        for key in ("AB","FG"):
            for name,obj in fold.fittings(model,stocks,key).items():
                installed[name] = fold.place(obj,key,pose)
        end = m["fixedWidth"]+m["overhang"]
        setup.update(fold=True, door_width=m["doorWidth"], door_depth=m["doorDepth"],
                     edge=end, origin=[pose[4].real,pose[4].imag], face=0,
                     frame=end+m["reveal"], front=0, colors=model["colors"])
    else:
        cfg,model,*_ = get_design(record)
        m = model["m"]
        pose = min(model["samples"],key=lambda p:abs(p["deg"]-angle))
        if abs(pose["deg"]-angle)>1e-5:
            raise ValueError("Use a sampled opening angle")
        for name,spec in cfg["fabrication"]["pieces"].items():
            local = cad.local_pose(cad.load_solid(folder/(name+".stl")),model,spec)
            installed[name] = cad.place(local,pose,spec["body"])
        installed.update(cad.hardware(model,pose,folder))
        setup.update(fold=False,door_depth=m["panel"],edge=m["edge"],origin=pose["G"],
                     face=m["door"],frame=m["frame"],front=model["samples"][0]["G"][1]+m["door"]-setup["front_setback"],
                     colors=cfg["colors"])
    setup["folder"] = folder.name
    setup["objects"] = {}
    staging.mkdir(parents=True,exist_ok=True)
    for name,obj in installed.items():
        cad.mesh(obj).export(staging/(name+".stl"))
        setup["objects"][name] = cad.finish(name)
    return setup


def piece_images(root, selected):
    """Use the shared printed-piece renderer, keeping each kit in one folder."""
    from working_printed_pieces import render_jobs
    jobs = []
    for src in (root/"parts").glob("oobb_part_hinge_*/working.yaml"):
        if selected not in src.parent.name:
            continue
        for piece in yaml.safe_load(src.read_bytes())["hinge_pieces"]:
            role = piece["role"]
            path = src.with_name(role+".stl")
            jobs.append(dict(target=path.with_suffix(".png"), size=360,
                             objects=[[str(path), cad.finish(role), [0, 0, 0], [0, 0, 0]]]))
    if jobs:
        render_jobs(jobs, root=root)


def main(**kwargs):
    root = Path(kwargs.get("root",Path(__file__).resolve().parent)).resolve()
    selected = kwargs.get("filter","")
    blender = kwargs.get("blender",shutil.which("blender"))
    preview = kwargs.get("preview",False)
    if not blender:
        raise RuntimeError("Blender is required to render installed hinges")
    if not preview:
        piece_images(root, selected)
    with TemporaryDirectory() as tmp:
        jobs = {}
        for src in sorted((root/"parts").glob("oobb_part_hinge_*/working.yaml"), reverse=True):
            record = yaml.safe_load(src.read_bytes())
            if "installation" not in record["oobb_details"]["hinge"]:
                continue
            jobs[src.parent.name] = installation(record,src.parent,Path(tmp)/src.parent.name)
        if not any(selected in name for name in jobs):
            return
        manifest = Path(tmp)/"shots.json"
        manifest.write_text(json.dumps(jobs),"utf8")
        subprocess.run([blender,"-b","--factory-startup","--python-exit-code","1","-P",
                        str(root/"presentation/scripts/installed.py"),"--",str(manifest),
                        "preview" if preview else "publish",selected],check=True,cwd=root)


if __name__ == "__main__":
    main()
