"""Check the actual generated solids and the corresponding plan envelopes."""
from itertools import combinations
from math import cos, sin, radians, sqrt, dist
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from shapely.affinity import affine_transform
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from hinge.cad import pose_transform
from hinge.scad import openscad


def compare_motion(folder, samples):
    """Compare all seven centres from the SCAD solver with the offline lab."""
    with TemporaryDirectory() as tmp:
        probe = Path(tmp)/"points.scad"
        probe.write_text(f'use <{(folder/"animation.scad").as_posix()}>\n'
                         f'for (i=[0:{len(samples)-1}]) echo(pose(90*i/{len(samples)-1}));\n',
                         encoding="utf-8")
        log = openscad(probe, probe.with_suffix(".csg"))
    points = [json.loads(line[6:]) for line in log.splitlines() if line.startswith("ECHO: ")]
    maximum = max(dist(p, sample[key]) for row, sample in zip(points, samples, strict=True)
                  for p, key in zip(row, "ABCDEFG", strict=True))
    # Command-line echo rounds to six significant figures.
    if maximum > .0001:
        raise ValueError(f"SCAD and browser differ by {maximum} mm")
    return round(maximum,7)


def verify(model,parts,specs,installed):
    m=model["m"]
    # Seven pivots, four additional through-clamps and eight flush mounting screws.
    bounds={k:v.bounding_box() for k,v in installed.items()}
    for a,b in combinations(installed,2):
        x,y=bounds[a],bounds[b]
        if any(x[i+3]<=y[i]+1e-7 or y[i+3]<=x[i]+1e-7 for i in range(3)):
            continue
        overlap=(installed[a]^installed[b]).volume()
        if overlap>1e-5:
            raise ValueError(f"At assembly pose {a} intersects {b} by {overlap:.5f} mm^3")
    # Fill holes for conservative silhouettes. Keep ears in their respective layers.
    footprint={}
    for name,part in parts.items():
        body=specs[name]["body"]
        if body in ("AB","FG"):
            continue
        footprint[body]=unary_union([Polygon(loop).buffer(0) for loop in part.project().to_polygons()])
    for k in ('EF','CDG'):
        for index,q in enumerate(model['arms'][k]['clamps'],1):
            footprint[f'{k} clamp {index}']=Point(q).buffer(m['spacerRadius'])
    for k in ('AB','FG'):
        layout=model[k]
        offset=-layout['pins'][0]
        front=m['frame' if k=='AB' else 'door']-m['plate']
        rect=lambda a,b,c,d:box(c,a,d,b) if k=='AB' else box(a,c,b,d)
        r=layout['radius']
        boss=m['pegRadius' if k=='AB' else 'innerR']
        footprint[k]=unary_union([rect(x-r,x+r,0,front).union(
            Point(0,x).buffer(boss) if k=='AB' else Point(x,0).buffer(boss)) for x in (0,m[k])])
        footprint[k+' plate']=rect(offset-layout['w']/2,offset+layout['w']/2,front,front+m['plate'])
        # Reserve the extra M6 on the full side row too, including hex vertices.
        side=offset-(m['columns']-1)*m['pitch']/2
        radius=m['hexAF']/sqrt(3)
        footprint[k+' hex']=rect(side-radius,side+radius,front-m['hexDepth'],front)
        # Check both ends of the opposing plate, including the corner nuts.
        radius=m["cornerAF"]/sqrt(3)
        footprint[k+' corners']=unary_union([
            rect(offset+u-radius,offset+u+radius,front-m["cornerDepth"],front)
            for u,v in layout["corners"]])
        # A projection along each mounting normal bounds the full circular tool path.
        radius=m['cornerCylinder']/2
        length=sum(m[key] for key in ('frame','door','AC','BD','CD','DE','DG','EF','FG'))+layout['w']
        footprint[k+' access']=unary_union([rect(offset+u-radius,offset+u+radius,front-length,front)
                                            for u,v in layout['corners']])
    minima={}
    tool_gap=float("inf")
    for p in model['samples']:
        shapes={}
        for key,poly in footprint.items():
            angle,(x,y,_)=pose_transform(p,key.split()[0])
            c,s=cos(radians(angle)),sin(radians(angle))
            shapes[key]=affine_transform(poly,[c,-s,s,c,x,y])
        for access,opposite in (('AB access','FG'),('FG access','AB')):
            for target in (' plate',' corners',' hex'):
                tool_gap=min(tool_gap,shapes[access].distance(shapes[opposite+target]))
                if shapes[access].intersects(shapes[opposite+target]):
                    raise ValueError(f"{access} blocked by {opposite+target} at {p['deg']:.2f}")
        for group in (['AB','EF','CDG'],['FG','AC','BDE','CDG clamp 1','CDG clamp 2','EF clamp 1','EF clamp 2']):
            for a,b in combinations(group+['AB plate','FG plate','AB hex','FG hex'],2):
                if a.split()[0]==b.split()[0]:
                    continue
                gap=shapes[a].distance(shapes[b])
                pair=a+' / '+b
                if gap<=0:
                    raise ValueError(f"{pair} interferes at {p['deg']:.2f} deg")
                if pair not in minima or minima[pair]['gap_mm']>gap:
                    minima[pair]={'gap_mm':round(gap,4),'at_deg':round(p['deg'],3)}
    band=model['AB']['band']
    flat=((m['rows']-1)*m['pitch']-band-m['hexAF'])/2
    swept=flat+m['hexAF']/2-m['hexAF']/sqrt(3)
    tip=band-m['screwLength']
    peg_tip=m['pegBossDepth']+m['forkGap']+m['guideDepth']-m['pegLength']
    assert 0<peg_tip<m['guideDepth']
    high=max(band/2,model["AB"]["high"],-model["AB"]["low"])
    limit=((m["rows"]-1)*m["pitch"]-m["cornerCylinder"])/2
    # Bound the actual solids along the pivot axes. Plan rotation preserves Z.
    beam_extent=max(max(abs(z) for z in solid.bounding_box()[2::3])
                    for name,solid in parts.items() if specs[name]["body"] not in ("AB","FG"))
    assert abs(beam_extent-band/2)<1e-4 and beam_extent<limit
    access_gap=limit-high
    assert access_gap>0
    for key,solid in installed.items():
        if key.startswith("screw_"):
            top=model["AB"]["high"] if key in ("screw_A","screw_B") else band/2
            assert abs(solid.bounding_box()[5]-top)<1e-5
    assert swept>0 and tip>0 and tip<m['trapFloor']
    assert m['layer']<min(m['spacerHeight'],m['forkGap']) and m['pin']<m['small']
    assert m['nutHeight']<m['trapHeight'] and m['nutAF']<m['trapAF']
    assert min(len(model[k]['corners']) for k in ('AB','FG'))==4
    assert model['samples'][0]['deg']<.001 and model['samples'][-1]['deg']>89.999
    samples, reference = model["samples"], model["reference"]
    worst = min(samples, key=lambda p:p["gap"])
    if worst["gap"] < m["margin"]:
        raise ValueError(f"Door gap below margin at {worst['deg']:.2f} degrees")

    # Align G at closed. Differences in mounting offsets should not look like motion.
    def displacement(row, start):
        return tuple(x-y for x,y in zip(row["G"], start["G"], strict=True))

    def retreat(path):
        at_ten = min(path, key=lambda p:abs(p["deg"]-10))
        return round(-displacement(at_ten, path[0])[0],4)

    deviation = max(dist(displacement(p,samples[0]), displacement(q,reference[0]))
                    for p,q in zip(samples,reference,strict=True))
    return dict(units="mm",assembly_solids=len(installed),sample_count=len(model['samples']),
                closed_door_gap_mm=round(samples[0]["gap"],4),
                minimum_door_gap=round(worst["gap"],4),
                minimum_door_gap_angle_deg=round(worst["deg"],3),
                g_retreat_at_10_deg_mm=retreat(samples),
                reference_g_retreat_at_10_deg_mm=retreat(reference),
                max_g_displacement_error_mm=round(deviation,4),
                beam_layers_mm=[m["upper"],m["layer"],m["lower"]],
                moving_stack_mm=round(2*beam_extent,4),
                beam_to_corner_cylinder_mm=round(limit-beam_extent,4),
                moving_axial_play_mm=round(m["spacerHeight"]-m["layer"],4),
                frame_axial_play_mm=round(m["forkGap"]-m["layer"],4),
                screw_length_mm=m["screwLength"],
                mounting_screw_length_mm=m["mountLength"],
                flush_mounting_heads=sum(k.startswith("mount_") for k in installed),
                corner_flat_clearance=round(flat,4),corner_rotating_clearance=round(swept,4),
                corner_tool_to_opposite_mount_mm=round(tool_gap,4),
                corner_cylinder_diameter=m['cornerCylinder'],stack_to_cylinder_gap=round(access_gap,4),
                frame_peg_recess=round(peg_tip,4),flush_screw_heads=sum(k.startswith("screw_") for k in installed),
                screw_tip_recess=round(tip,4),plate_patterns={k:model[k] for k in ('AB','FG')},
                same_layer_minima=minima)
