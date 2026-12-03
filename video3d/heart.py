# Beating heart scenes. python heart.py SHOT START END W H SAMPLES OUTDIR
import bpy,math,sys,os
from mathutils import Vector,Euler
SHOT,START,END,W,H,SAMP,OUT=sys.argv[-7],int(sys.argv[-6]),int(sys.argv[-5]),int(sys.argv[-4]),int(sys.argv[-3]),int(sys.argv[-2]),sys.argv[-1]
FPS=12;HERE=os.path.dirname(os.path.abspath(__file__))
P=dict(heart_beat=dict(bpm=72,big=1.0,orbit=(-25,15),dist=8.4,lens=62),
       heart_big=dict(bpm=66,big=1.13,orbit=(20,-5),dist=8.0,lens=62))[SHOT]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
bpy.ops.wm.stl_import(filepath=os.path.join(HERE,'assets','heart.stl'));o=bpy.context.selected_objects[0]
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS');o.location=(0,0,0)
d=max(o.dimensions);o.scale=[3/d]*3;bpy.ops.object.transform_apply(scale=True)
o.rotation_euler=Euler((math.radians(90),0,0));bpy.ops.object.transform_apply(rotation=True)
o.rotation_euler=Euler((0,0,math.radians(-90)));bpy.ops.object.transform_apply(rotation=True)
bpy.ops.object.shade_smooth()
# pivot for beating: lower body of the heart
piv=bpy.data.objects.new('piv',None);sc.collection.objects.link(piv);piv.location=(0,0,-0.35);o.parent=piv;o.location=(0,0,0.35)
m=bpy.data.materials.new('h');m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF']
p.inputs['Subsurface Weight'].default_value=0.5;p.inputs['Subsurface Radius'].default_value=(1,.25,.15);p.inputs['Subsurface Scale'].default_value=0.08
p.inputs['Roughness'].default_value=0.42;p.inputs['Coat Weight'].default_value=0.2;p.inputs['Coat Roughness'].default_value=0.25
tc=nt.nodes.new('ShaderNodeTexCoord');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=4;n.inputs['Detail'].default_value=8
nt.links.new(tc.outputs['Object'],n.inputs['Vector'])
cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(0.17,0.015,0.02,1);cr.color_ramp.elements[1].color=(0.42,0.06,0.06,1)
nt.links.new(n.outputs['Fac'],cr.inputs['Fac']);nt.links.new(cr.outputs['Color'],p.inputs['Base Color'])
n2=nt.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=60;n2.inputs['Detail'].default_value=12;nt.links.new(tc.outputs['Object'],n2.inputs['Vector'])
b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=0.25;nt.links.new(n2.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs['Normal'],p.inputs['Normal'])
o.data.materials.append(m)
cam=bpy.data.cameras.new('c');cam.lens=P['lens'];co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
cam.dof.use_dof=True;cam.dof.focus_distance=P['dist'];cam.dof.aperture_fstop=4.0
rig=bpy.data.objects.new('rig',None);sc.collection.objects.link(rig);co.parent=rig;co.location=(0,-P['dist'],0.25)
co.rotation_euler=(Vector((0,0,-0.55))-co.location).to_track_quat('-Z','Y').to_euler()
for loc,e,c,sz in [((-4,-5,4),900,(1,.93,.88),5),((5,2,2),1700,(1,.68,.58),2),((0,-6,-4),220,(.8,.85,1),6),((-3,4,3),900,(1,.8,.75),3)]:
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;l.color=c;lo=bpy.data.objects.new('l',l);sc.collection.objects.link(lo);lo.location=loc
    lo.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(0.035,0.006,0.008,1)
def beat(t,bpm):
    ph=(t*bpm/60)%1.0
    return math.exp(-((ph-0.15)/0.08)**2)  # systolic squeeze
sc.render.fps=FPS
for f in range(START-1,END+2):
    t=f/FPS;bt=beat(t,P['bpm']);B=P['big']
    piv.scale=(B*(1-0.06*bt),B*(1-0.06*bt),1-0.035*bt)
    a0,a1=P['orbit'];total=8.0;rig.rotation_euler=Euler((0,0,math.radians(a0+(a1-a0)*min(1,t/total))))
    piv.keyframe_insert('scale',frame=f);rig.keyframe_insert('rotation_euler',frame=f)
sc.render.engine='CYCLES';sc.cycles.samples=SAMP;sc.cycles.use_denoising=True;sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=0.5
sc.render.resolution_x=W;sc.render.resolution_y=H
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
os.makedirs(OUT,exist_ok=True)
for f in range(START,END+1):
    sc.frame_set(f);sc.render.filepath=os.path.join(OUT,f'{SHOT}_{f:04d}.png');bpy.ops.render.render(write_still=True)
