"""Use the exported OOBB solids for fit checks, print packaging and presentation."""
from pathlib import Path
from math import atan2, degrees
from tempfile import TemporaryDirectory
import json

from manifold3d import Mesh, Manifold as Solid
import trimesh
import yaml

from hinge.scad import openscad


def load_solid(path):
    obj = trimesh.load_mesh(path)
    if not obj.is_volume:
        raise ValueError(f"Non-manifold export {path}")
    solid = Solid(Mesh(obj.vertices.astype("float32"), obj.faces.astype("uint32")))
    if solid.is_empty() or len(solid.decompose()) != 1:
        raise ValueError(f"Invalid export {path}, {solid.status()}")
    return solid


def local_pose(solid, model, spec):
    m = model["m"]
    if spec["body"] == "AB":
        return solid.rotate((0,-90,0)).translate((m["frame"],-model["AB"]["pins"][0],0))
    if spec["body"] == "FG":
        return solid.rotate((90,0,0)).translate((-model["FG"]["pins"][0],m["door"],0))
    half = model["AB"]["band"]/2
    levels = dict(upper=half-m["upper"], lower=-half, middle=(m["lower"]-m["upper"]-m["layer"])/2)
    return solid.translate((0,0,levels[spec["side"]]))


def pose_transform(p, body):
    if body=='AB':
        return 0,(0,0,0)
    x,y=p[body[0]]
    u,v=p[body[1]]
    return degrees(atan2(v-y,u-x)),(x,y,0)


def place(solid,p,body):
    angle,offset=pose_transform(p,body)
    return solid.rotate((0,0,angle)).translate(offset)


def hardware_stocks(folder, **kwargs):
    modules = kwargs.get("modules", ("screw", "captive", "corner"))
    stocks = {}
    source = (folder/"assembled.scad").read_text(encoding="utf-8").rsplit("assembly(open_angle);",1)[0]
    with TemporaryDirectory() as tmp:
        for key in modules:
            src = Path(tmp)/f"{key}.scad"
            src.write_text(source + f"{key}();", encoding="utf-8")
            target = src.with_suffix(".stl")
            openscad(src, target)
            stocks[key] = load_solid(target)
    return stocks


def hardware(model, p, folder):
    stocks = hardware_stocks(folder, modules=("screw", "captive", "mount_screw"))
    m = model["m"]
    half = model["AB"]["band"]/2
    mid = (m["lower"]-m["upper"])/2
    for k in "ABCDEFG":
        body = "EF" if k in "EF" else "CDG"
        top = mid+m["forkGap"]/2+m["pegBossDepth"] if k in "AB" else half
        angle = 90 if k in "AB" else pose_transform(p, body)[0]
        ceiling = (mid+m["forkGap"]/2 if k in "AB" else -half+m["trapFloor"])+m["trapHeight"]
        yield "screw_"+k, stocks["screw"].rotate((0,0,angle)).translate((*p[k],top))
        yield "nut_"+k, stocks["captive"].rotate((0,0,angle)).translate((*p[k],ceiling-m["nutHeight"]))
    for body in ("EF","CDG"):
        nut_z = -half+m["trapFloor"]+m["trapHeight"]-m["nutHeight"]
        for index,xy in enumerate(model["arms"][body]["clamps"],1):
            for key, part, z in (("screw","screw",half), ("nut","captive",nut_z)):
                yield f"{key}_{body}_clamp_{index}", place(stocks[part].translate((*xy,z)),p,body)
    for body in ("AB", "FG"):
        for i, xy in enumerate(model[body]["mounting"]):
            screw = stocks["mount_screw"].translate((*xy,m["plate"]))
            if abs(screw.bounding_box()[5]-m["plate"])>1e-5:
                raise ValueError("M3 mounting screw head is not flush")
            screw = screw.rotate((90,0,0))
            if body == "AB":
                screw = screw.mirror((1,-1,0)).translate((m["frame"],-model["AB"]["pins"][0],0))
            else:
                screw = screw.translate((-model["FG"]["pins"][0],m["door"],0))
            yield f"mount_{body}_{i+1}", place(screw,p,body)


def mesh(solid):
    raw=solid.to_mesh()
    obj=trimesh.Trimesh(raw.vert_properties[:,:3],raw.tri_verts,process=False)
    if not obj.is_volume or len(solid.decompose())!=1:
        raise ValueError(f"Invalid or disconnected solid {solid.status()}")
    return obj


def build(cfg,model,folder,**kwargs):
    render=kwargs.get("render",True)
    specs=cfg["fabrication"]["pieces"]
    print_set=trimesh.Scene()
    parts={}
    installed={}
    p=min(model['samples'],key=lambda s:abs(s['deg']-cfg['initial_angle']))
    origins = yaml.safe_load((folder/"plates.yaml").read_bytes())["origins_mm"]
    for role, spec in specs.items():
        printed = load_solid(folder/f"{role}.stl")
        parts[role] = local_pose(printed, model, spec)
        installed[role] = place(parts[role], p, spec["body"])
        obj = mesh(printed).apply_translation(origins[role])
        print_set.add_geometry(obj,geom_name=role,node_name=role)
    print_set.export(folder/"working.3mf")
    installed.update(hardware(model,p,folder))
    assembly=trimesh.Scene()
    for role,solid in installed.items():
        color=finish(role)
        item=mesh(solid)
        item.visual.face_colors=trimesh.visual.color.hex_to_rgba(cfg['colors'][color])
        item.apply_scale(.001)  # glTF coordinates are metres.
        assembly.add_geometry(item,geom_name=role,node_name=role)
    assembly.export(folder/'assembly.glb')
    from hinge.verify import verify, compare_motion
    report=verify(model,parts,specs,installed)
    closed = [place(solid, model["samples"][0], specs[name]["body"]).bounding_box()
              for name, solid in parts.items()]
    size = [max(b[i+3] for b in closed)-min(b[i] for b in closed) for i in range(2)]
    old = cfg["fabrication"]["previous_closed_mm"]
    report["closed_plan_mm"] = [round(v,3) for v in size]
    report["previous_closed_plan_mm"] = old
    report["closed_area_reduction_percent"] = round(100*(1-size[0]*size[1]/(old[0]*old[1])),2)
    report["max_scad_echo_difference_mm"] = compare_motion(folder,model["samples"])
    (folder/'fit_check.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    if render:
        render_view(folder,installed)


def finish(name):
    if name.startswith(('arm_AC','arm_BDE','arm_AF','arm_BG')):
        return 'black'
    return 'teal' if name.startswith(('frame','door','arm','back_AB')) else 'steel'


def render_view(folder,installed):
    from helper.blender import pipeline
    with TemporaryDirectory() as tmp:
        objects=[]
        for name,solid in installed.items():
            path=Path(tmp)/(name+'.stl')
            mesh(solid).export(path)
            objects.append(pipeline.instance(path=path,material=finish(name)))
        view=pipeline.recipe('blender',dict(helper='blender/printed',eye=[-1,-.8,1.55],margin=1.04,transparent=False))
        settings=dict(objects=objects,views={'assembly':view},width=1080,height=960,samples=16,bevel_mm=.045)
        pipeline.render([(folder,settings)])
