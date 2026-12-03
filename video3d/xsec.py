# Cut-open artery: healthy (stretchy) vs stiff (thick, narrow, fatty build-up). python xsec.py SHOT START END W H SAMPLES OUTDIR
import bpy,bmesh,math,random,sys,os
from mathutils import Euler,Vector
SHOT,START,END,W,H,SAMP,OUT=sys.argv[-7],int(sys.argv[-6]),int(sys.argv[-5]),int(sys.argv[-4]),int(sys.argv[-3]),int(sys.argv[-2]),sys.argv[-1]
FPS=12;random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def pm(name,col,rough=0.5,ssw=0.3,ssr=(1,.3,.2),coat=0.0,noise=None,bump=0.35):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=col;p.inputs['Roughness'].default_value=rough;p.inputs['Subsurface Weight'].default_value=ssw
    p.inputs['Subsurface Radius'].default_value=ssr;p.inputs['Subsurface Scale'].default_value=0.2;p.inputs['Coat Weight'].default_value=coat
    if noise:
        tc=nt.nodes.new('ShaderNodeTexCoord');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=noise;n.inputs['Detail'].default_value=8
        nt.links.new(tc.outputs['Object'],n.inputs['Vector']);b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump
        nt.links.new(n.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs['Normal'],p.inputs['Normal'])
    return m
M_int=pm('int',(0.85,0.50,0.48,1),0.4,0.5,coat=0.1,noise=30)
M_med=pm('med',(0.42,0.03,0.04,1),0.5,0.45,noise=14,bump=0.5)
M_adv=pm('adv',(0.55,0.20,0.18,1),0.6,0.4,noise=8)
M_plq=pm('plq',(0.86,0.64,0.26,1),0.45,0.6,(1,.8,.4),noise=20,bump=0.6)
L=7.0
def ring(r_in,r_out,mat,name):
    bm=bmesh.new();seg=110;rows=24;a0=math.radians(35);a1=2*math.pi-math.radians(35);g={}
    for i in range(seg+1):
        a=a0+(a1-a0)*i/seg
        for j in range(rows+1):
            y=-L/2+L*j/rows
            g[('o',i,j)]=bm.verts.new((r_out*math.cos(a),y,r_out*math.sin(a)));g[('i',i,j)]=bm.verts.new((r_in*math.cos(a),y,r_in*math.sin(a)))
    for i in range(seg):
        for j in range(rows):
            bm.faces.new((g[('o',i,j)],g[('o',i+1,j)],g[('o',i+1,j+1)],g[('o',i,j+1)]));bm.faces.new((g[('i',i,j+1)],g[('i',i+1,j+1)],g[('i',i+1,j)],g[('i',i,j)]))
    for j in range(rows):
        for i in (0,seg):
            f=[g[('o',i,j)],g[('o',i,j+1)],g[('i',i,j+1)],g[('i',i,j)]];bm.faces.new(f if i==seg else f[::-1])
    for i in range(seg):
        for j in (0,rows):
            f=[g[('o',i,j)],g[('o',i+1,j)],g[('i',i+1,j)],g[('i',i,j)]];bm.faces.new(f if j==0 else f[::-1])
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    for f in me.polygons:f.use_smooth=True
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.materials.append(mat);return o
# plaque lumps (scaled in by morph amount)
plq=[]
rs=random.Random(9)
for k in range(14):
    a=rs.uniform(math.radians(110),math.radians(250));y=rs.uniform(-3,3);s=rs.uniform(0.2,0.32)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1)
    o=bpy.context.object;o.data.materials.append(M_plq);bpy.ops.object.shade_smooth();plq.append((o,a,y,s))
# red blood cells
def rbc():
    bm=bmesh.new();prof=[];N=24
    for i in range(N+1):
        x=i/N;r=0.5*x;h=0.25*math.sqrt(max(0,1-x*x))*(0.20+2.0*x*x-1.12*x**4);prof.append((r,max(h,0.012)))
    pts=prof+[(r,-h) for r,h in reversed(prof)][1:];rows=[]
    for s in range(40):
        a=2*math.pi*s/40;rows.append([bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for r,z in pts])
    for s in range(40):
        A=rows[s];B=rows[(s+1)%40]
        for k in range(len(pts)-1):
            try:bm.faces.new((A[k],B[k],B[k+1],A[k+1]))
            except Exception:pass
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);me=bpy.data.meshes.new('c');bm.to_mesh(me);bm.free()
    for f in me.polygons:f.use_smooth=True
    return me
cme=rbc();cme.materials.append(pm('cell',(0.42,0.01,0.02,1),0.55,0.55,(1,.1,.06),coat=0.03))
cells=[]
for k in range(30):
    o=bpy.data.objects.new('c',cme);sc.collection.objects.link(o)
    cells.append(dict(o=o,a=random.uniform(0,6.28),r=random.uniform(0,1),y0=random.uniform(-L/2,L/2),v=random.uniform(0.5,0.8),rot=Vector((random.uniform(0,6),random.uniform(0,6),0)),spin=Vector((random.uniform(-1,1),random.uniform(-1,1),0))))
cam=bpy.data.cameras.new('cam');cam.lens=34;cam.dof.use_dof=True;cam.dof.focus_distance=8.6;cam.dof.aperture_fstop=5.6
co=bpy.data.objects.new('cam',cam);sc.collection.objects.link(co);sc.camera=co
for loc,e,c in [((5,2,4),900,(1,.95,.9)),((-4,-3,3),450,(1,.85,.8)),((0,6,-3),350,(.9,.9,1)),((2,9,2),500,(1,.9,.85))]:
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=4;l.color=c;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(0.035,0.006,0.008,1)
sc.render.engine='CYCLES';sc.cycles.samples=SAMP;sc.cycles.use_denoising=True;sc.render.resolution_x=W;sc.render.resolution_y=H
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Punchy'
def beat(t,bpm=72):
    ph=(t*bpm/60)%1.0;return math.exp(-((ph-0.15)/0.09)**2)
def morph(t):
    if SHOT=='xsec_healthy':return 0.0
    if SHOT=='xsec_stiff':return 1.0
    x=min(1,max(0,(t-1.0)/5.5));return x*x*(3-2*x)
os.makedirs(OUT,exist_ok=True)
rings=[]
for f in range(START,END+1):
    t=f/FPS;m=morph(t);bt=beat(t)
    for r_ in rings:bpy.data.objects.remove(r_,do_unlink=True)
    lum=1.0-0.30*m; t_med=0.22+0.28*m; stretch=1+0.07*bt*(1-0.85*m)
    r0=lum*stretch;r1=r0+0.05;r2=r1+t_med*(1-0.25*(stretch-1));r3=r2+0.17
    rings=[ring(r0,r1,M_int,'i'),ring(r1,r2,M_med,'m'),ring(r2,r3,M_adv,'a')]
    for (o,a,y,s) in plq:
        k=max(0.001,(m-0.25)/0.75) if m>0.25 else 0.001
        o.location=((r0-0.01)*math.cos(a),y,(r0-0.01)*math.sin(a));o.scale=(s*0.6*k,s*2.2*k,s*1.4*k);o.rotation_euler=Euler((0,-a,0))
    for c in cells:
        y=((c['y0']+c['v']*t*(1+1.2*bt)+L/2)%L)-L/2;r=c['r']*(r0-0.3)
        c['o'].location=(r*math.cos(c['a']),y,r*math.sin(c['a']));c['o'].rotation_euler=Euler(tuple(c['rot']+c['spin']*t));c['o'].scale=(.5,.5,.5)
    co.location=(3.0+0.25*t/8,8.6-0.4*t/8,2.7);co.rotation_euler=(Vector((0,0.9,-0.85))-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(OUT,f'{SHOT}_{f:04d}.png');bpy.ops.render.render(write_still=True)
