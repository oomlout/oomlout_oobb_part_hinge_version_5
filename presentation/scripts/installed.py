"""Blender entry point called by working_lifestyle.py. Geometry inputs are in mm."""
import bpy
import json
import sys
from math import radians, sin, cos, pi
from mathutils import Vector
from pathlib import Path

arg,mode,selected = sys.argv[sys.argv.index("--")+1:]
manifest = Path(arg)
root = Path(__file__).resolve().parents[2]
jobs = json.loads(manifest.read_text("utf8"))
preview = mode=="preview"
scale = .01
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
cycles = bpy.context.preferences.addons["cycles"].preferences
try:
    cycles.compute_device_type = "OPTIX"
    cycles.get_devices()
    for d in cycles.devices:
        d.use = d.type=="OPTIX"
    gpu = any(d.use for d in cycles.devices)
except TypeError:
    gpu = False


def rgb(code):
    return tuple(((v/255+.055)/1.055)**2.4 if v>10 else v/3294.6 for v in bytes.fromhex(code.lstrip("#")))+(1,)


def finish(name, color, rough=.42, metal=0):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.diffuse_color=rgb(color)
    b=mat.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value=rgb(color)
    b.inputs["Roughness"].default_value=rough
    b.inputs["Metallic"].default_value=metal
    return mat


def surface(mat,grain=None,tones=None,layers=False):
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    bs=nodes.get("Principled BSDF")
    def node(kind,x,y):
        n=nodes.new("ShaderNode"+kind)
        n.location=(x,y)
        return n
    tex=node("TexCoord",-1120,0)
    vec=node("VectorMath",-920,0)
    vec.operation="MULTIPLY"
    link(tex.outputs['Object'],vec.inputs[0])
    vec.inputs[1].default_value=grain or (1,1,1)
    noise=node("TexNoise",-700,100)
    link(vec.outputs[0],noise.inputs['Vector'])
    noise.inputs["Scale"].default_value=1 if grain else 1600
    noise.inputs["Detail"].default_value=5 if grain else 2
    noise.inputs["Roughness"].default_value=.57
    noise.inputs["Distortion"].default_value=.78 if grain else 0
    if tones:
        ramp=node("ValToRGB",-460,180)
        ramp.color_ramp.elements[0].color=rgb(tones[0])
        ramp.color_ramp.elements[0].position=.25
        ramp.color_ramp.elements[1].color=rgb(tones[1])
        ramp.color_ramp.elements[1].position=.74
        ramp.color_ramp.elements.new(.49).color=rgb(tones[2])
        link(noise.outputs["Fac"],ramp.inputs[0])
        link(ramp.outputs[0],bs.inputs["Base Color"])
    bump=node("Bump",-160,-240)
    src=noise.outputs["Fac"]
    if layers:
        lines=node("TexWave",-660,-230)
        lines.bands_direction='Z'
        lines.inputs["Scale"].default_value=2*pi/(.20*scale*20)
        link(tex.outputs['Object'],lines.inputs["Vector"])
        mix=node("MixRGB",-410,-210)
        mix.inputs[0].default_value=.62
        link(src,mix.inputs[1])
        link(lines.outputs[0],mix.inputs[2])
        src=mix.outputs[0]
    bump.inputs['Strength'].default_value=.22 if grain else .17
    bump.inputs['Distance'].default_value=.00045 if grain else .00024
    link(src,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return mat


def unit(v):
    return Vector(v)*scale


def style(obj,name,mat,bevel=0):
    obj.name=name
    obj.data.materials.append(mat)
    if bevel:
        mod=obj.modifiers.new('Eased edges','BEVEL')
        mod.width=bevel*scale
        mod.segments=3
        mod.limit_method='ANGLE'
        mod.harden_normals=True
        obj.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return obj


def box(name,at,size,mat,bevel=0,zrot=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=unit(at))
    obj=bpy.context.object
    obj.dimensions=unit(size)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    obj.rotation_euler.z=radians(zrot)
    return style(obj,name,mat,bevel)


def light(name,at,aim,power,size,color,ratio=1):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='RECTANGLE'
    data.size=size*scale
    data.size_y=data.size*ratio
    data.color=color
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.location=unit(at)
    obj.rotation_euler=(unit(aim)-obj.location).to_track_quat('-Z','Y').to_euler()


def panel(name,xy,angle,reach,depth,height,mat,ply,lining):
    # XY is the hinge-side end of the mounting face. Local -X runs into the board.
    a=radians(angle)
    def pos(x,y,z=0):
        return (xy[0]+x*cos(a)-y*sin(a),xy[1]+x*sin(a)+y*cos(a),z)
    box(name,pos(-reach/2-.55,depth/2,65),(reach-1.10,depth,height),mat,.42,angle)
    for i in range(11):
        box(name+' · ply',pos(-.59,depth*(i+.5)/11,65),(1.18,depth/11,height),
            ply if i%2 else lining,.038,angle)


def pencil(x,y,z,angle,paint,wood,graphite):
    a=radians(angle)
    for start,end,r1,r2,mat in ((0,3,.1,1.05,graphite),(3,17,1.05,3.65,wood),(17,155,3.65,3.65,paint)):
        mid=(start+end)/2
        bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=r1*scale,radius2=r2*scale,
            depth=(end-start)*scale,location=unit((x+mid*cos(a),y+mid*sin(a),z+3.16)))
        obj=bpy.context.object
        obj.rotation_euler=(0,pi/2,a)
        style(obj,"Hex pencil",mat,.065)


def workshop(job):
    folded=job["fold"]
    oak=surface(finish('Oiled birch','#CC9559'),(45,310,4.3),('#B77A45','#EDC599','#D69E68'))
    maple=surface(finish('Maple veneer','#E5B982'),(221,33,6.2),('#B87A43','#FBE1B8','#E5B988'))
    face=surface(finish('Satin blue laminate','#244557'),(180,180,54),('#253E4D','#324E59','#2B4655'))
    ply=surface(finish('End grain','#E6C088'),(90,30,4),('#AE6946','#EFD6A4','#D4A374'))
    glue=surface(finish('Cross grain','#895632'),(22,24,70),('#683C22','#DAAB75','#AC7341'))
    table=surface(finish('Bench','#B87741'),(4,168,55),('#71452C','#D69F60','#AE6C3C'))
    brass=finish('Brushed brass','#C99650',.32,.8)
    edge=job["edge"]
    a=radians(-job["angle"])
    x,y=job["origin"]
    off=job["face"]
    door_end=(x+edge*cos(a)-off*sin(a),y+edge*sin(a)+off*cos(a))
    panel('Door',door_end,-job["angle"],job["door_width"],job["door_depth"],214,
          maple if folded else face,ply,glue)
    if folded:
        # Rear panel extends in -Y, with the outward normal towards the hinge.
        box('Backing',(job["frame"]-190,-job["backing_depth"]/2,65),
            (380,job["backing_depth"],214),face,.45)
    else:
        panel('Cabinet side',(job["frame"]+job["backing_depth"],job["front"]),90,245,job["backing_depth"],214,oak,ply,glue)
    box('Bench',(0,0,-59),(1000,1400,34),table,2)
    box('Workshop wall',(380,0,220),(20,1600,900),maple)
    if not folded:
        pencil(-28,10,-42,-78,finish("Sunflower",job["colors"]["yellow"]),maple,finish("Graphite","#242324"))
    for j in range(5):
        box("Tool rack",(174,-120+j*48,95),(48,42,290),face,.9)
        box("Pull",(146,-120+j*48,35),(11,22,8),brass,1)


def setup(job):
    scene.name=job["title"]
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=.1
    scene.unit_settings.length_unit='MILLIMETERS'
    scene.world=bpy.data.worlds.new("Sky fill")
    scene.world.use_nodes=True
    world=scene.world.node_tree.nodes.get("Background")
    world.inputs[0].default_value=(.80,.92,1,1)
    world.inputs[1].default_value=.15
    scene.view_settings.exposure=-.52
    scene.render.engine='CYCLES'
    scene.cycles.device='GPU' if gpu else 'CPU'
    scene.cycles.samples=10 if preview else 80
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=7
    scene.render.resolution_x=960 if preview else 2400
    scene.render.resolution_y=600 if preview else 1500
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=96
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - High Contrast'
    scene.render.filepath='//../parts/'+job['folder']+'/installed.jpg'
    colors=job['colors']
    mats={'steel':finish("Stainless steel","#C2C6C9",.26,.92)}
    for k in ('teal','black'):
        mats[k]=surface(finish("OOBB · "+k,colors[k],.38),layers=True)
    for name,key in job["objects"].items():
        bpy.ops.wm.stl_import(filepath=str(manifest.parent/job["folder"]/(name+'.stl')),global_scale=scale)
        ob=bpy.context.object
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        style(ob,name,mats[key],.045 if key=='steel' else .09)
    workshop(job)
    target=unit(job["target"])
    cam=bpy.data.cameras.new("Macro 70 mm")
    cam.lens=70
    cam.clip_start=.01
    camera=bpy.data.objects.new("Installed view",cam)
    scene.collection.objects.link(camera)
    scene.camera=camera
    camera.location=target+Vector(job["eye"]).normalized()*(job["field"]*scale*cam.lens/36)
    camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    cam.dof.use_dof=True
    cam.dof.focus_distance=(camera.location-target).length
    cam.dof.aperture_fstop=3.8
    cam.dof.aperture_blades=8
    aim=job["target"]
    light('Window',(-90,110,195),aim,89,98,(1,.9,.76),1.3)
    light('Softbox',(-158,-65,100),aim,21,125,(.76,.91,1),.5)
    light('Edge',(63,86,130),aim,68,75,(1,.92,.8),.38)
    light('Reflector',(-45,3,-32),aim,.8,80,(.93,.97,1),.3)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.shading.color_type='MATERIAL'


views=[]
for index,job in enumerate(jobs.values()):
    scene=bpy.context.scene if not index else bpy.data.scenes.new(job["title"])
    bpy.context.window.scene=scene
    setup(job)
    views.append((scene,job))

bpy.context.window.scene=views[0][0]
if not preview:
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'presentation'/'hinges.blend'),compress=True,relative_remap=False)
for scene,job in views:
    if selected not in job['folder']:
        continue
    bpy.context.window.scene=scene
    if preview:
        scene.render.filepath=str(root/'build'/('fold.jpg' if job['fold'] else 'six.jpg'))
    bpy.ops.render.render(write_still=True,scene=scene.name)
