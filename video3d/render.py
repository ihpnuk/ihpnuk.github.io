# IHPN-UK Learn video: inside-the-artery 3D scenes (Blender / Cycles). Usage:
# python render.py SHOT START END W H SAMPLES OUTDIR
import bpy, bmesh, math, random, sys, os
from mathutils import Euler, Vector
SHOT,START,END,W,H,SAMP,OUT=sys.argv[-7],int(sys.argv[-6]),int(sys.argv[-5]),int(sys.argv[-4]),int(sys.argv[-3]),int(sys.argv[-2]),sys.argv[-1]
FPS=12
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
P=dict(  # per-shot settings
 fly   =dict(cam=(0.35,-0.25),camv=0.9, look=(86,4,172), flow=2.2, pulse=0.035, focus=5.0, f=1.8),
 pulse =dict(cam=(0.2,-0.1), camv=0.15,look=(88,2,176), flow=1.6, pulse=0.07,  focus=4.2, f=1.8),
 high  =dict(cam=(1.2,-0.6), camv=0.25,look=(84,10,160),flow=3.6, pulse=0.13,  focus=3.0, f=1.6, hot=1),
 wall  =dict(cam=(1.9,0.2),  camv=0.35,look=(90,0,128), flow=2.0, pulse=0.05,  focus=1.4, f=1.4),
 plaque=dict(cam=(0.5,-0.3),camv=0.55,look=(87,5,168),flow=1.4, pulse=0.02,  focus=3.5, f=2.0, plq=1),
 calm  =dict(cam=(-0.3,0.4), camv=0.35,look=(88,-3,184),flow=0.9, pulse=0.03,  focus=4.5, f=2.0),
 back  =dict(cam=(0.0,0.0),  camv=-0.5,look=(90,0,180), flow=1.2, pulse=0.03,  focus=0.6, f=1.2),
)[SHOT]
def coords(nt,node,scale=None):
    tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],node.inputs['Vector'])
# ---- artery wall
bpy.ops.mesh.primitive_cylinder_add(vertices=180,radius=3.0,depth=70,location=(0,-30,0),rotation=(math.pi/2,0,0),end_fill_type='NOTHING')
tube=bpy.context.object
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.subdivide(number_cuts=240);bpy.ops.mesh.flip_normals();bpy.ops.object.mode_set(mode='OBJECT')
tx=bpy.data.textures.new('folds','CLOUDS');tx.noise_scale=0.9;tx.noise_depth=2
d=tube.modifiers.new('d','DISPLACE');d.texture=tx;d.texture_coords='GLOBAL';d.strength=0.8;d.mid_level=0.5
bpy.ops.object.shade_smooth()
m=bpy.data.materials.new('wall');nt=m.node_tree if m.node_tree else None
m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF']
p.inputs['Subsurface Weight'].default_value=0.35;p.inputs['Subsurface Radius'].default_value=(1.0,0.25,0.15);p.inputs['Subsurface Scale'].default_value=0.3
p.inputs['Roughness'].default_value=0.3;p.inputs['Coat Weight'].default_value=0.35;p.inputs['Coat Roughness'].default_value=0.12
n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=0.35;n.inputs['Detail'].default_value=6;coords(nt,n)
cr=nt.nodes.new('ShaderNodeValToRGB');
hot=P.get('hot',0)
cr.color_ramp.elements[0].color=(0.20,0.012,0.02,1) if not hot else (0.26,0.01,0.015,1)
cr.color_ramp.elements[1].color=(0.66,0.18,0.18,1) if not hot else (0.78,0.12,0.12,1)
nt.links.new(n.outputs['Fac'],cr.inputs['Fac']);nt.links.new(cr.outputs['Color'],p.inputs['Base Color'])
# endothelial cell mosaic, stretched along the flow (y)
mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.0,0.35,1.0);coords(nt,mp)
v=nt.nodes.new('ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=7;nt.links.new(mp.outputs['Vector'],v.inputs['Vector'])
vr=nt.nodes.new('ShaderNodeMath');vr.operation='POWER';vr.inputs[1].default_value=0.35;nt.links.new(v.outputs['Distance'],vr.inputs[0])
n2=nt.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=6;n2.inputs['Detail'].default_value=10;coords(nt,n2)
mx=nt.nodes.new('ShaderNodeMath');mx.operation='MULTIPLY_ADD';mx.inputs[1].default_value=0.35
nt.links.new(n2.outputs['Fac'],mx.inputs[0]);nt.links.new(vr.outputs[0],mx.inputs[2])
b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=0.45;b.inputs['Distance'].default_value=0.05
nt.links.new(mx.outputs[0],b.inputs['Height']);nt.links.new(b.outputs['Normal'],p.inputs['Normal'])
tube.data.materials.append(m)
# ---- fatty plaque patches (plaque shot)
if P.get('plq'):
    pm_=bpy.data.materials.new('plq');pm_.use_nodes=True;q=pm_.node_tree.nodes['Principled BSDF']
    q.inputs['Subsurface Weight'].default_value=0.7;q.inputs['Subsurface Radius'].default_value=(1,.7,.3);q.inputs['Roughness'].default_value=0.32;q.inputs['Coat Weight'].default_value=0.3
    pnt=pm_.node_tree;ptc=pnt.nodes.new('ShaderNodeTexCoord');pn=pnt.nodes.new('ShaderNodeTexNoise');pn.inputs['Scale'].default_value=3;pn.inputs['Detail'].default_value=10
    pnt.links.new(ptc.outputs['Object'],pn.inputs['Vector']);pr=pnt.nodes.new('ShaderNodeValToRGB')
    pr.color_ramp.elements[0].color=(0.62,0.36,0.10,1);pr.color_ramp.elements[1].color=(0.92,0.74,0.30,1)
    pnt.links.new(pn.outputs['Fac'],pr.inputs['Fac']);pnt.links.new(pr.outputs['Color'],q.inputs['Base Color'])
    pn2=pnt.nodes.new('ShaderNodeTexNoise');pn2.inputs['Scale'].default_value=25;pn2.inputs['Detail'].default_value=12;pnt.links.new(ptc.outputs['Object'],pn2.inputs['Vector'])
    pb=pnt.nodes.new('ShaderNodeBump');pb.inputs['Strength'].default_value=0.6;pnt.links.new(pn2.outputs['Fac'],pb.inputs['Height']);pnt.links.new(pb.outputs['Normal'],q.inputs['Normal'])
    rs=random.Random(5)
    for k in range(18):
        a=rs.uniform(0,6.283);y=rs.uniform(-30,1)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=rs.uniform(0.7,1.2),location=(3.0*math.cos(a),y,3.0*math.sin(a)))
        ob=bpy.context.object;ob.scale=(0.42,rs.uniform(1.6,2.6),1.3);ob.rotation_euler=Euler((0,-a,0))
        dm=ob.modifiers.new('d','DISPLACE');dm.texture=tx;dm.strength=0.35;dm.texture_coords='GLOBAL';ob.data.materials.append(pm_);bpy.ops.object.shade_smooth()
# ---- red blood cell (biconcave disc)
def rbc_mesh():
    bm=bmesh.new();prof=[];N=30
    for i in range(N+1):
        x=i/N;r=0.5*x
        h=0.25*math.sqrt(max(0,1-x*x))*(0.20+2.0*x*x-1.12*x**4)
        prof.append((r,max(h,0.012)))
    pts=prof+[(r,-h) for r,h in reversed(prof)][1:];seg=56;rows=[]
    for s in range(seg):
        a=2*math.pi*s/seg;rows.append([bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for r,z in pts])
    for s in range(seg):
        A=rows[s];B=rows[(s+1)%seg]
        for k in range(len(pts)-1):
            try: bm.faces.new((A[k],B[k],B[k+1],A[k+1]))
            except Exception: pass
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
    me=bpy.data.meshes.new('rbc');bm.to_mesh(me);bm.free()
    for f in me.polygons: f.use_smooth=True
    return me
def mat(name,col,ssw,ssr,rough,coat,emis=0):
    mm=bpy.data.materials.new(name);mm.use_nodes=True;q=mm.node_tree.nodes['Principled BSDF']
    q.inputs['Base Color'].default_value=col;q.inputs['Subsurface Weight'].default_value=ssw;q.inputs['Subsurface Radius'].default_value=ssr
    q.inputs['Subsurface Scale'].default_value=0.15;q.inputs['Roughness'].default_value=rough;q.inputs['Coat Weight'].default_value=coat;q.inputs['Coat Roughness'].default_value=0.12
    if emis: q.inputs['Emission Color'].default_value=col;q.inputs['Emission Strength'].default_value=emis
    return mm
rme=rbc_mesh();rme.materials.append(mat('rbc',(0.40,0.008,0.018,1),0.6,(1.0,0.10,0.06),0.55,0.04))
# white blood cell: bumpy pale sphere; platelets: small irregular pale discs
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=0.42);wbc=bpy.context.object
wt=bpy.data.textures.new('wb','VORONOI');wt.noise_scale=0.12
dd=wbc.modifiers.new('d','DISPLACE');dd.texture=wt;dd.strength=0.06;bpy.ops.object.shade_smooth()
wbc.data.materials.append(mat('wbc',(0.85,0.74,0.62,1),0.8,(1.0,0.6,0.4),0.45,0.2));wme=wbc.data;bpy.data.objects.remove(wbc)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=0.09);pl=bpy.context.object;pl.scale=(1,1,0.35);bpy.ops.object.transform_apply(scale=True)
pt=bpy.data.textures.new('pl','CLOUDS');pt.noise_scale=0.05;dp=pl.modifiers.new('d','DISPLACE');dp.texture=pt;dp.strength=0.03
bpy.ops.object.modifier_apply(modifier='d');bpy.ops.object.shade_smooth()
pl.data.materials.append(mat('plt',(0.45,0.20,0.12,1),0.6,(1,0.5,0.3),0.5,0.1));pme=pl.data;bpy.data.objects.remove(pl)
# ---- movers
NEAR,FAR=2.0,-44.0
movers=[]
def add(me,n,rmax,speed,scale):
    for i in range(n):
        o=bpy.data.objects.new('m',me);sc.collection.objects.link(o)
        a=random.uniform(0,6.283);r=math.sqrt(random.uniform(0,1))*rmax
        s=random.uniform(*scale);o.scale=(s,s,s)
        movers.append(dict(o=o,a=a,r=r,y0=random.uniform(FAR,NEAR),v=speed*random.uniform(0.8,1.2),
            rot=Vector((random.uniform(0,6.3),random.uniform(0,6.3),random.uniform(0,6.3))),
            spin=Vector((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1)))*1.2,wob=random.uniform(0,6.3)))
add(rme,120,2.25,P['flow'],(0.85,1.1))
add(pme,22,2.3,P['flow']*0.9,(0.6,1.0))
# ---- camera + light
cam=bpy.data.cameras.new('cam');cam.lens=22;cam.dof.use_dof=True;cam.dof.aperture_fstop=P['f'];cam.dof.focus_distance=P['focus']
co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co
L=bpy.data.lights.new('L','POINT');L.energy=650;L.color=(1,0.93,0.86);L.shadow_soft_size=0.5
lo=bpy.data.objects.new('L',L);sc.collection.objects.link(lo)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0,0,1)
def beat(t):  # 72 bpm, sharp systolic push
    ph=(t*1.2)%1.0
    return math.exp(-((ph-0.12)/0.09)**2)
def place(f):
    t=f/FPS;camy=-P['camv']*t;bt=beat(t)
    k=1+P['pulse']*bt
    tube.scale=(k,1,k) if False else tube.scale
    tube.scale=(k,k,1)  # cylinder rotated: local x,y are radial
    co.location=(P['cam'][0]*k,camy,P['cam'][1]*k)
    lk=P['look'];co.rotation_euler=Euler((math.radians(lk[0]+0.6*math.sin(t*0.7)),math.radians(lk[1]+0.5*math.sin(t*0.5)),math.radians(lk[2])))
    lo.location=(co.location.x+0.5,camy-0.3,co.location.z+0.6)
    surge=1+1.4*bt
    for m_ in movers:
        y=m_['y0']-m_['v']*t-0.35*P['flow']*bt*0.15
        span=NEAR-FAR;y=camy+FAR+((y-FAR)%span)
        r=m_['r']*k;a=m_['a']+0.05*math.sin(t+m_['wob'])
        x,z=r*math.cos(a),r*math.sin(a)
        dx,dz=x-co.location.x,z-co.location.z;dd=math.hypot(dx,dz)
        if camy-2.2<y<camy+1.0 and dd<1.0:  # keep the lens clear of giant blurry cells
            sfac=1.0/max(dd,0.05);x,z=co.location.x+dx*sfac,co.location.z+dz*sfac
        m_['o'].location=(x,y,z)
        m_['o'].rotation_euler=Euler(tuple(m_['rot']+m_['spin']*t))
# keyframe for motion blur
sc.render.fps=FPS;sc.frame_start=START;sc.frame_end=END
for f in range(START-1,END+2):
    place(f)
    for ob in [tube,co,lo]+[m_['o'] for m_ in movers]:
        ob.keyframe_insert('location',frame=f);ob.keyframe_insert('rotation_euler',frame=f)
    tube.keyframe_insert('scale',frame=f)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SAMP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6
sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=0.5
sc.render.resolution_x=W;sc.render.resolution_y=H
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
os.makedirs(OUT,exist_ok=True)
for f in range(START,END+1):
    sc.frame_set(f);sc.render.filepath=os.path.join(OUT,f'{SHOT}_{f:04d}.png');bpy.ops.render.render(write_still=True)
