"""Opposed four-bar. All print dimensions come from the populated OOMP record."""
import cmath
import json
from math import degrees, hypot, radians, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory

from hinge.scad import primitives, openscad


def solve(m, angle):
    """Intersect circles about A and the translated B on the folded branch."""
    a, b, f, g = (complex(*m[k]) for k in "ABFG")
    r = cmath.exp(-1j*radians(angle))
    offset = (g-f)*r
    q = b-a-offset
    x = (m["AF"]**2-m["BG"]**2+abs(q)**2)/(2*abs(q))
    h2 = m["AF"]**2-x*x
    if h2 <= 0:
        raise ValueError(f"Four-bar toggle at {angle} degrees")
    tip = a+complex(x, sqrt(h2))*q/abs(q)
    return a,b,tip,tip+offset,tip-f*r,r


def layout(m, fixed):
    w = m["fixedWidth"] if fixed else m["slideWidth"]
    centre = w/2 + (0 if fixed else m["slideInset"])
    h = m["plateHeight"]
    holes, small, corners = [], [], []
    # Each fork occupies only its own axial lane. Include both hard stop roots.
    roots = []
    for key, sign in zip("AB" if fixed else "FG", (-1,1)):
        x = m[key][0]
        ends = [sign*(m["lane"]-m["slot"]/2-m["guide"]),
                sign*(m["lane"]+m["slot"]/2+m["ear"])]
        roots.append((x-m["lugR"], x+m["lugR"], min(ends), max(ends)))
    roots.append((*m["closedStop" if fixed else "openStop"],
                  -m["lane"]-m["slot"]/2, -m["lane"]+m["slot"]/2))
    for i in range(2*m["columns"]-1):
        for j in range(2*m["rows"]-1):
            u = (i-m["columns"]+1)*m["pitch"]/2
            v = (j-m["rows"]+1)*m["pitch"]/2
            major = i%2 == j%2 == 0
            radius = m["bore" if major else "head"]/2
            # Rotating the rear print into the assembly reverses its local V axis.
            z = -v if fixed else v
            if any(hypot(max(x0-u-centre, u+centre-x1, 0), max(y0-z,z-y1,0))
                   < radius+m["web"] for x0,x1,y0,y1 in roots):
                continue
            (holes if major else small).append([u,v])
            if major and abs(u)==(m["columns"]-1)*m["pitch"]/2 and abs(v)==(m["rows"]-1)*m["pitch"]/2:
                corners.append([u,v])
    if len(corners) != 4:
        raise ValueError("Fork blocks corner mounting hole")
    return dict(w=w,h=h,centre=centre,holes=holes,small=small,corners=corners)


def design(part, **kwargs):
    from working_hinge import palette
    root = kwargs.get("root", Path(__file__).resolve().parents[1])
    data = part["oobb_details"]
    cfg = data["hinge"]
    fab = cfg["fabrication"]
    m = dict(cfg["layout"], **fab["dimensions"], plate=data["depth"],
             columns=data["width"], rows=data["height"])
    m["fixedWidth"] = m["columns"]*m["pitch"]-m["trim"]
    m["plateHeight"] = m["rows"]*m["pitch"]-m["trim"]
    for k in ("AF","BG"):
        m[k] = abs(complex(*m[k[1]])+m["faceGap"]*1j-complex(*m[k[0]]))
    angle = solve(m,m["limit"])
    m["endSlope"] = ((angle[0]-angle[2])/angle[5]).imag/((angle[0]-angle[2])/angle[5]).real
    if abs(solve(m,0)[4]-m["faceGap"]*1j)>1e-6:
        raise ValueError("Folded configuration is on the other branch")
    space = fab["print_spacing_mm"]
    h,w,r = m["plateHeight"],m["fixedWidth"],m["armR"]
    y = h+2*space+r
    origins = [[space+w/2,space+h/2],[2*space+w+m["slideWidth"]/2,space+h/2],
               [space+r,y],[2*space+3*r+m["AF"],y]]
    return cfg, dict(m=m, AB=layout(m,True), FG=layout(m,False), origins=origins, colors=palette(root))


def compile_fold(cfg,model):
    fab = cfg["fabrication"]
    values = dict(model["m"], **model["colors"], bed=model["origins"], explode=fab["explode_mm"])
    for key in ("AB","FG"):
        for name in ("centre","small","corners"):
            values[key+"_"+name] = model[key][name]
    lines = [f'$fn={fab["scad_facets"]};']
    lines.extend(f"{key}={json.dumps(value)};" for key,value in values.items())
    lines.append(primitives(model,fab))
    lines.append(Path(__file__).with_name("fold.scad").read_text("utf8"))
    return "\n".join(lines)



def place(solid, key, pose):
    a,b,f,g,o,r = pose
    position, axis = {"AB":(0j,1),"FG":(o,r),"AF":(a,f-a),"BG":(b,g-b)}[key]
    return solid.rotate((0,0,degrees(cmath.phase(axis)))).translate((position.real,position.imag,0))


def local_prints(model, prints):
    m = model["m"]
    local = {}
    for key, solid in prints.items():
        if key in ("AB","FG"):
            local[key] = solid.rotate((-90 if key=="AB" else 90,0,0)).translate((model[key]["centre"],0,0))
        else:
            sign = -1 if key=="AF" else 1
            local[key] = solid.translate((0,0,sign*m["lane"]-m["layer"]/2))
    return local


def fittings(model, stocks, key, **kwargs):
    m = model["m"]
    items = {}
    for pivot, sign in zip(key, (-1,1)):
        x,y = m[pivot]
        inside = m["lane"]+m["slot"]/2
        for name,z in (("screw",inside+m["ear"]),("captive",inside+m["trapHeight"]-m["nutHeight"])):
            obj = stocks[name]
            if name == "captive":
                obj = obj.rotate((0,0,m["nutAngle"]))
            obj = obj.translate((x,y,z))
            items[name+"_"+pivot] = obj if sign==1 else obj.mirror((0,0,1))
    use_hex = kwargs.get("hexes",False)
    for i,uv in enumerate(model[key]["corners"] if use_hex else m["mounting"]):
        if not use_hex and uv not in model[key]["small"]:
            raise ValueError(f"Mounting screw blocked at {key} {uv}")
        nut = stocks["corner" if use_hex else "screw"]
        obj = nut.translate((*uv,m["plate"])).rotate((-90 if key=="AB" else 90,0,0))
        items[f"mount_{key}_{i}"] = obj.translate((model[key]["centre"],0,0))
    return items


def collision(one,two):
    a,b = one.bounding_box(),two.bounding_box()
    if any(a[i+3]<=b[i]+1e-6 or b[i+3]<=a[i]+1e-6 for i in range(3)):
        return 0
    return abs((one^two).volume())


def verify_fold(model,local,hardware,folder):
    from itertools import combinations
    from shapely.geometry import Polygon, box
    m = model["m"]
    limit = m["limit"]
    # Hardware is stationary within its own mount. Check every seat once.
    for key,group in hardware.items():
        for a,b in combinations({key:local[key],**group}.items(),2):
            if collision(a[1],b[1])>1e-4:
                raise ValueError(f"Seat collision {a[0]} / {b[0]}")
    end = m["lane"]+m["slot"]/2+m["ear"]
    access = ((m["rows"]-1)*m["pitch"]-m["cornerCylinder"])/2-end
    if access<=0 or m["lane"]<=m["slot"]/2+m["guide"] or m["slot"]<=m["layer"]:
        raise ValueError("Check corner access, link layers and fork thickness")
    samples = round(2*limit)+1
    left,right = m["fixedWidth"],0
    min_gap = tool_gap = float("inf")
    rear = box(0,0,m["fixedWidth"],m["plate"])
    def transformed(left,top,right,bottom,o,r):
        points = (o+complex(x,y)*r for x,y in ((left,top),(right,top),(right,bottom),(left,bottom)))
        return Polygon([(p.real,p.imag) for p in points])
    peak = 0
    for i in range(samples):
        angle = i*limit/(samples-1)
        p = solve(m,angle)
        current = {k:place(v,k,p) for k,v in local.items()}
        for (ka,a),(kb,b) in combinations(current.items(),2):
            overlap = collision(a,b)
            peak = max(peak,overlap)
            if overlap>1e-4:
                raise ValueError(f"{angle}° {ka}/{kb} overlap {overlap:.6f} mm³")
        for name in ("AF","BG","FG"):
            bounds = current[name].bounding_box()
            left,right = min(left,bounds[0]),max(right,bounds[3])
        # Both plates have a full-width band at the corner rows. The links and
        # ears stay axially outside the tool paths. Check both opposing faces.
        o,r = p[4:]
        x = m["slideInset"]
        front = transformed(x,-m["plate"],x+m["slideWidth"],0,o,r)
        min_gap = min(min_gap,front.distance(rear))
        for key,opposite in (("AB",front),("FG",rear)):
            for u in {pt[0] for pt in model[key]["corners"]}:
                x = model[key]["centre"]+u
                radius = m["cornerCylinder"]/2
                lo,hi = m["plate"],m["plate"]+m["toolDepth"]
                envelope = (box(x-radius,lo,x+radius,hi) if key=="AB" else
                            transformed(x-radius,-hi,x+radius,-lo,o,r))
                tool_gap = min(tool_gap,envelope.distance(opposite))
    if left<0 or right>m["fixedWidth"] or tool_gap<=0:
        raise ValueError(f"Envelope error {left}, {right}, opposing clearance {min_gap}")

    # Check the two deliberate travel stops and the panel sweep separately.
    stops = []
    for angle,key in ((-1,"AB"),(limit+1,"FG")):
        p = solve(m,angle)
        overlap = collision(place(local[key],key,p),place(local["AF"],"AF",p))
        if overlap<.001:
            raise ValueError(f"No positive stop at {key}")
        stops.append(round(overlap,5))
    right_edge = m["fixedWidth"]+m["overhang"]
    left_edge = right_edge-m["doorWidth"]
    intervals = round(limit*100)
    side = [float("inf")]*2
    for i in range(intervals+1):
        o,r = solve(m,i*limit/intervals)[4:]
        side[0] = min(side[0],(o+left_edge*r).real-left_edge+m["reveal"])
        side[1] = min(side[1],right_edge+m["reveal"]-(o+complex(right_edge,m["doorDepth"])*r).real)
    if min(side)<0:
        raise ValueError("Panel exits the selected opening")
    with TemporaryDirectory() as tmp:
        src = Path(tmp)/"compare.scad"
        src.write_text(f'use <{(folder/"animation.scad").as_posix()}>\n'
                       f'for(i=[0:{samples-1}])echo(pose(i/2));\n',encoding="utf8")
        log = openscad(src,src.with_suffix(".csg"))
    rows = [json.loads(line[6:]) for line in log.splitlines() if line.startswith("ECHO: ")]
    error = max(abs(complex(*pt)-q) for i,row in enumerate(rows)
                for pt,q in zip(row,solve(m,i/2)[:5],strict=True))
    if error>.0001 or len(rows)!=samples:
        raise ValueError("SCAD and Python solvers disagree")
    return dict(units="mm",sample_count=samples,peak_print_overlap_mm3=round(peak,7),
                stop_overlap_one_degree_beyond_mm3=stops,max_scad_difference_mm=round(error,7),
                moving_x_mm=[round(left,4),round(right,4)],corner_cylinder_diameter=m["cornerCylinder"],
                corner_axial_margin_mm=round(access,3),min_opposite_face_mm=round(min_gap,3),
                tool_to_opposite_mm=round(tool_gap,3),
                running_clearance_mm=round(m["slot"]-m["layer"],3),
                arm_centres_mm={k:round(m[k],5) for k in ("AF","BG")},
                plate_patterns={k:model[k] for k in ("AB","FG")},
                side_clearances_mm=[round(x,4) for x in side],panel_sample_count=intervals+1)


def publish(part, folder, **kwargs):
    import trimesh
    from hinge.cad import load_solid, mesh, hardware_stocks, finish, render_view
    render = kwargs.get("render",True)
    cfg,model = design(part)
    packed = trimesh.Scene()
    prints = {}
    for spec,xy in zip(part["hinge_pieces"],model["origins"],strict=True):
        name = spec["role"]
        obj = load_solid(folder/(name+".stl"))
        raw = trimesh.load_mesh(folder/(name+".stl"))
        if abs(obj.volume()-raw.volume) > .001:
            raise ValueError(f"{name} changed during mesh conversion")
        prints[spec["body"]] = obj
        packed.add_geometry(mesh(obj).apply_translation([*xy,0]),node_name=name,geom_name=name)
    local = local_prints(model,prints)
    stocks = hardware_stocks(folder)
    hardware = {k:fittings(model,stocks,k) for k in ("AB","FG")}
    report = verify_fold(model,local,hardware,folder)
    (folder/"fit_check.json").write_text(json.dumps(report,indent=2)+"\n","utf8")
    packed.export(folder/"working.3mf")
    pose = solve(model["m"],cfg["initial_angle"])
    installed = {p["role"]:place(local[p["body"]],p["body"],pose) for p in part["hinge_pieces"]}
    for key,group in hardware.items():
        installed.update({name:place(obj,key,pose) for name,obj in group.items()})
    scene = trimesh.Scene()
    for name,solid in installed.items():
        obj = mesh(solid).apply_scale(.001)
        obj.visual.face_colors = trimesh.visual.color.hex_to_rgba(model["colors"][finish(name)])
        scene.add_geometry(obj,node_name=name,geom_name=name)
    scene.export(folder/"assembly.glb")
    if render:
        render_view(folder,installed)

    write_lab(folder,model)


def write_lab(folder,model):
    import subprocess
    from base64 import b64encode
    base = Path(__file__).parent
    library = (base/"fold.js").read_text("utf8")
    data = json.dumps(model,separators=(",",":"))
    cmd = f"const model={data};\n"+library+"""
    const m=model.m;
    console.log(JSON.stringify([scene(m,true).source,plates(m,true),
      Array.from({length:181},(_,i)=>pose(m,i*m.limit/180))]));
    """
    motion,patterns,poses = json.loads(subprocess.run(["node","-"],input=cmd,
        capture_output=True,check=True,encoding="utf8").stdout)
    for point in poses:
        p = solve(model["m"],point["a"])
        if max(abs(complex(*point[k])-q) for k,q in zip("FGO",p[2:5],strict=True))>1e-6:
            raise ValueError("Standalone drawing and part solver disagree")
    (folder/"oobb.svg").write_text(motion,"utf8")
    (folder/"plates.svg").write_text(patterns,"utf8")
    page = (base/"fold.html.in").read_text("utf8")
    page = page.replace("__MODEL__",data).replace("__FOLD__",library)
    preview = folder/"assembly.png"
    if preview.exists():
        page = page.replace("__RENDER__",b64encode(preview.read_bytes()).decode("ascii"))
    else:
        page = page.replace("__RENDER__","").replace('id="preview"', 'id="preview" hidden')
    for file in (folder/"hinge.html",folder.parents[1]/"fold_flat_lab.html"):
        file.write_text(page,"utf8")
