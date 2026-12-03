# Version 4 editor (no people photos; animated monitor, phone and icon scenes): mixes 3D clips, medical illustrations and real photos.
# python3 edit3.py WORKDIR MEDIA_DIR reel|web
import json,os,subprocess,sys,re,urllib.parse,glob
from PIL import Image,ImageFilter,ImageEnhance
W=sys.argv[1];MED=sys.argv[2];MODE=sys.argv[3];HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(HERE,'..','out');VO=os.path.join(W,'vo')
for d in ('ov','seg'):os.makedirs(f'{W}/{d}',exist_ok=True)
def run(c):subprocess.run(c.replace("ffmpeg ","ffmpeg -nostdin ",1),shell=True,check=True,stdin=subprocess.DEVNULL)
def dur(f):return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
FPS=30;PAD_IN=0.35;PAD_OUT=0.45;XF=0.3;FW,FH=1080,1920
D3='3D illustration'
SA='Image: scientificanimations.com, CC BY-SA 4.0'
BL='Image: Blausen Medical, CC BY 3.0'
LY='Image: Patrick J. Lynch, CC BY 2.5'
UT='Photo: Ed Uthman, CC BY 2.0'
PX='Photo: Pexels (models)'
def shot(name):
    m=f'{W}/shot_{name}.mp4'
    if os.path.exists(m):return m
    ch=sorted(glob.glob(f'{OUT}/{name}_*.mp4'))
    open(f'{W}/{name}.txt','w').write(''.join(f"file '{c}'\n" for c in ch))
    # frame blending, not motion-compensated interpolation (that warped the cells)
    run(f"ffmpeg -v error -y -f concat -safe 0 -i {W}/{name}.txt -vf \"scale={FW}:{FH}:flags=lanczos,minterpolate=fps={FPS}:mi_mode=blend,eq=contrast=1.04:saturation=0.92:gamma=1.02,vignette=PI/5\" -c:v libx264 -crf 15 -pix_fmt yuv420p {m}")
    return m
def ease(p):return p*p*(3-2*p)
_cache={}
def load(f,maxside=3400):
    if f in _cache:return _cache[f]
    im=Image.open(os.path.join(MED,f))
    if im.mode in ('RGBA','LA','P'):
        im=im.convert('RGBA');bgw=Image.new('RGBA',im.size,(255,255,255,255));bgw.alpha_composite(im);im=bgw
    im=im.convert('RGB')
    if max(im.size)>maxside:
        k=maxside/max(im.size);im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    _cache[f]=im;return im
def render_img(v,L,out):
    im=load(v['f']);w,h=im.size;n=int(round(L*FPS))
    p=subprocess.Popen(f"ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt rgb24 -s {FW}x{FH} -r {FPS} -i - -c:v libx264 -crf 16 -pix_fmt yuv420p {out}",shell=True,stdin=subprocess.PIPE)
    a=v.get('a',(0.5,0.5,1.0));b=v.get('b',(0.5,0.5,1.08))
    if v.get('m','fill')=='fit':
        s0=max(FW/w,FH/h);cw,ch=FW/s0,FH/s0
        bg=im.transform((FW,FH),Image.EXTENT,((w-cw)/2,(h-ch)/2,(w+cw)/2,(h+ch)/2),resample=Image.BICUBIC)
        bg=ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(38))).enhance(0.42)
        fg=im.convert('RGBA');fw=v.get('fw',1000);cy=v.get('y',690)
    else:
        s0=max(FW/w,FH/h)
    for i in range(n):
        t=ease(i/max(1,n-1));cx=a[0]+(b[0]-a[0])*t;cy0=a[1]+(b[1]-a[1])*t;z=a[2]+(b[2]-a[2])*t
        if v.get('m','fill')=='fit':
            s=fw/w*z;ox=FW/2-cx*w*s;oy=cy-cy0*h*s
            layer=fg.transform((FW,FH),Image.AFFINE,(1/s,0,-ox/s,0,1/s,-oy/s),resample=Image.BICUBIC,fillcolor=(0,0,0,0))
            fr=bg.copy();fr.paste(layer,(0,0),layer)
        else:
            s=s0*z;ww,hh=FW/s,FH/s
            l=min(max(cx*w-ww/2,0),w-ww);tp=min(max(cy0*h-hh/2,0),h-hh)
            fr=im.transform((FW,FH),Image.EXTENT,(l,tp,l+ww,tp+hh),resample=Image.BICUBIC)
        p.stdin.write(fr.tobytes())
    p.stdin.close();p.wait()
E=lambda x:'<em>'+x+'</em>'
def I(f,cr,m='fill',a=(0.5,0.5,1.0),b=(0.5,0.5,1.08),tag=None,w=1,**k):return dict(k='img',f=f,cr=cr,m=m,a=a,b=b,tag=tag,w=w,**k)
def C(f,o=0,w=1,tag=None,full=False,dk=False):return dict(k='clip',f=f,o=o,cr='AI illustration',w=w,tag=tag,full=full,dk=dk)
def G(page,qs,w=1,tag=None):return dict(k='gen',page=page,qs=qs,cr='',w=w,tag=tag)
def V(s,o=0,w=1,tag=None):return dict(k='vid',s=s,o=o,cr=D3,w=w,tag=tag)
P5='px_5721672.jpg';P5L='px_5721671.jpg';PHW='px_7345454.jpg';PBP='px_7345452.jpg';PBP2='px_7345455.jpg';PMAN='px_6249103.jpg';PMAN2='px_6249094.jpg';PDOC='px_5215016.jpg'
NVD='c/F_b0052.png';BST='c/F_b0836.png';CLOG='c/sa_artery_0.jpg';FLOW='c/sa_athero_1.jpg';ATH='c/sa_rbc_0.jpg';STR='c/sa_stroke_0.jpg';LVH='c/lvh_0.jpg';SPEC='c/carotid_2.jpg';KID='c/sa_kidney_2.jpg';CLOT='c/sa_vessel_2.jpg';HART='c/sa_heart_2.jpg'
REEL=[
('h1',[C('bloodstream.mp4',o=2.5)],["High blood pressure","usually has "+E("no symptoms"),"So what is it doing","inside your "+E("body")+"?"]),
('v1',[V('heart_beat')],["Every "+E("heartbeat"),"pushes blood out","into your "+E("arteries")]),
('v2',[C('bloodstream.mp4')],["That push against","the artery walls","is your "+E("blood pressure")]),
('v3',[C('healthy_artery.mp4')],["Healthy arteries","are "+E("stretchy"),"They give a little","with every beat"]),
('v4',[C('artery_prog.mp4',w=1.2,tag='Fatty build-up over the years',full=True),I(CLOG,SA,a=(0.55,0.42,1.0),b=(0.55,0.42,1.12),tag='Fatty build-up inside an artery')],["But when pressure","stays "+E("too high")+" for years","the walls get",E("stiff")+" and "+E("narrow"),"and "+E("fatty material"),"can build up"]),
('n3',[C('brain_clot.mp4',w=1.2,tag='A clot blocking a brain artery',full=True),C('brain_leak.mp4',tag='A burst brain artery',full=True,dk=True)],["If an artery","to the "+E("brain"),"gets "+E("blocked")+" or "+E("bursts"),"it can cause a",E("stroke")]),
('v5',[C('heart_thick.mp4',tag='A thickened heart wall',full=True)],["Your heart has to",E("work harder"),"and your risk of",E("heart attack")+" or "+E("stroke"),"goes up"]),
('v7',[C('pharmacy.mp4',dk='pill',tag='A pharmacy blood pressure check')],[E("Black African")+" or",E("Black Caribbean")+" background?","Your risk is "+E("higher"),"Get checked at a",E("pharmacy")+" or "+E("GP surgery")]),
('n1',[G('phone.html','n=111')],["Worried?","Speak to your "+E("GP"),"a "+E("pharmacist"),"or "+E("NHS 111")]),
('l7',[V('heart_beat',3)],["Follow the",E("Igbo Healthcare"),E("Professionals Network"),E("IHPN-UK"),"Full video:",E("ihpnuk.github.io")],'end&s=reel&c=1'),
]
WEB=[
('v1',[V('heart_beat')],["Every "+E("heartbeat"),"pushes blood out","into your "+E("arteries")]),
('v2',[C('bloodstream.mp4')],["That push against","the artery walls","is your "+E("blood pressure")]),
('v8',[V('heart_beat',2)],["Each heartbeat has",E("two moments"),"As your heart "+E("squeezes"),"pressure "+E("peaks"),"The top number:",E("systolic")]),
('v9',[C('bloodstream.mp4',o=1.0,w=1.3),G('monitor.html','st=1&s=118&d=78&p=68&ok=1&v=Bottom%20number%3A%20diastolic')],["As your heart "+E("relaxes"),"pressure falls","to its "+E("lowest"),"The bottom number:",E("diastolic")]),
('x1',[C('pharmacy.mp4',dk='pill')],["A test takes","a "+E("couple of minutes"),"A "+E("cuff")+" goes around","your "+E("upper arm"),"It may feel "+E("tight"),"for a few seconds"]),
('x2',[G('monitor.html','st=1&s=126&d=79&p=69'),G('monitor.html','st=1&s=124&d=78&p=70')],["It may be done",E("twice"),"to make sure","it's "+E("accurate")]),
('v10',[G('monitor.html','st=1&s=142&d=91&p=74&v=At%20a%20check%3A%20140%2F90%2B%20is%20high',w=1.5),G('monitor.html','st=1&s=136&d=86&p=72&v=At%20home%3A%20135%2F85%2B%20is%20high')],[E("140/90")+" or higher","at a check","counts as "+E("high"),"At home:",E("135/85")+" or higher"]),
('v11',[C('healthy_artery.mp4')],["Healthy arteries",E("stretch")+" with each beat","then "+E("spring back")]),
('v12',[C('artery_prog.mp4',w=1.2,tag='Fatty build-up over the years',full=True),I(NVD,BL,m='fit',a=(0.5,0.5,1.0),b=(0.5,0.5,1.04),tag='Healthy vs narrowed artery'),I(SPEC,UT,a=(0.5,0.45,1.0),b=(0.5,0.45,1.08),tag='Real build-up, removed in surgery')],["Years of high pressure",E("damage")+" artery walls","They lose","their "+E("stretchiness"),E("stiffer")+" and "+E("narrower"),"easier for "+E("fatty material"),"to build up"]),
('v13',[C('brain_clot.mp4',w=1.2,tag='A clot blocking a brain artery',full=True),C('brain_leak.mp4',tag='A burst brain artery',full=True,dk=True),I(KID,SA,a=(0.5,0.5,1.0),b=(0.5,0.5,1.08),tag='A damaged kidney')],["A narrowed artery","to the "+E("brain"),"blocked, or bursts","can cause a "+E("stroke"),"It can also harm","your "+E("kidneys")+" and "+E("eyes")]),
('v14',[C('heart_thick.mp4',w=1.3,tag='A thickened heart wall',full=True),I(LVH,LY,m='fit',tag='A thickened heart wall')],["Your heart",E("works harder"),"and can become",E("enlarged"),"The good news:","bringing it "+E("down"),"helps "+E("protect"),"your heart"]),
('x6',[I(HART,SA,a=(0.75,0.6,1.3),b=(0.75,0.6,1.4),tag='A clogged heart artery'),V('heart_big',1)],["Untreated, it raises","your risk of",E("heart disease"),E("heart attacks")+", "+E("strokes"),E("heart failure"),E("kidney disease"),"and "+E("vascular dementia")]),
('v15',[C('bloodstream.mp4',o=1.5)],["Why don't more people","know they have it?","It usually has",E("no symptoms"),"You can feel","completely "+E("fine")]),
('v17',[G('icons.html','set=who')],["Higher risk:",E("getting older"),E("close relatives")+" with it",E("Black African")+",",E("Black Caribbean"),"or "+E("South Asian")+" background"]),
('x5',[G('icons.html','set=risk')],["Other risks:","too much "+E("salt"),"being "+E("overweight"),E("smoking"),"too much "+E("alcohol"),"long-term "+E("stress")]),
('l15',[G('monitor.html','st=1&s=138&d=86&p=72')],[E("40 or over")+"?","Not checked","for "+E("5 years")+"?","Get checked at a",E("pharmacy")+" or "+E("GP surgery")]),
('x4',[C('pharm_talk.mp4',dk='pill')],["Many pharmacies offer",E("free checks"),"if you're "+E("40 or over")]),
('v16',[G('monitor.html','st=1&s=148&d=93&p=88'),G('monitor.html','st=1&s=132&d=82&p=72',w=1.3)],["Clinic readings","can run "+E("high"),"if you're "+E("nervous"),"Your GP may ask you","to check "+E("at home"),"at least "+E("2 readings"),E("morning")+" and "+E("evening"),"over a few days"]),
('x3',[C('home2_close.mp4',w=1.0,full=True,dk='pill',tag='Checking at home'),G('icons.html','set=home',w=1)],["At home:","take a reading","write it down","wait "+E("1 minute"),"then do it "+E("again"),E("morning")+" and "+E("evening")]),
('v18',[G('icons.html','set=help')],["Lowering it",E("even a little")+" helps","Cut down on "+E("salt"),E("150 minutes"),"of exercise a week","alcohol under "+E("14 units"),"and "+E("don't smoke")]),
('x7',[C('healthy_artery.mp4',o=0.5)],["A "+E("balanced diet"),E("regular exercise"),"and a "+E("healthy weight"),"all help","Go easy on "+E("caffeine")]),
('x8',[G('icons.html','set=meds')],["A GP usually offers",E("medicine")+" if it's","very high, your risk","is higher, or it stays high","after "+E("lifestyle changes"),"Most are "+E("tablets"),E("once a day")]),
('x9',[G('phone.html','n=111')],["Call "+E("NHS 111")+" if you often","have "+E("headaches"),"or "+E("blurred vision"),"or chest pain","that "+E("comes and goes")]),
('x10',[G('phone.html','n=999')],["Call "+E("999"),"for sudden "+E("chest pain"),"that does "+E("not go away"),"It could be a",E("heart attack")]),
('n2',[V('heart_beat',1)],["General information","not medical advice","Worried? Speak to","your "+E("GP")+", a "+E("pharmacist"),"or "+E("NHS 111")]),
('l17',[V('heart_beat',3)],["Follow the",E("Igbo Healthcare"),E("Professionals Network"),E("IHPN-UK"),"for more health guides"],'end&s=web&c=1'),
]
TL=REEL if MODE=='reel' else WEB
def bk(v):return ('basepl_' if v.get('dk')=='pill' else 'basedk_' if v['k']=='gen' or v.get('dk') else 'base_')+key(v['cr'])
def key(s):return re.sub('[^a-z0-9]','_',s.lower())[:60]
jobs={};plan=[]
for i,row in enumerate(TL):
    vo,vis,cs=row[:3];end=row[3] if len(row)>3 else None
    d=dur(f'{VO}/{vo}.wav');L=PAD_IN+d+(2.4 if end else PAD_OUT)
    items=[];plain=[re.sub('<[^>]+>','',c) for c in cs];tot=sum(len(p) for p in plain);t=PAD_IN
    for k,c in enumerate(cs):
        seglen=d*len(plain[k])/tot;n=f'cap_{vo}_{k}';jobs[n]='m=cap&t='+urllib.parse.quote(c)
        items.append((n,t,(t+seglen) if k<len(cs)-1 else (PAD_IN+d+0.15 if end else L-0.1)));t+=seglen
    if end:
        n='card_'+key(end);jobs[n]='m='+end;items.append((n,L-2.2,L+1))
    for v in vis:
        jobs[bk(v)]='m=base&r='+urllib.parse.quote(v['cr'])+('&dk=2' if v.get('dk')=='pill' else '&dk=1' if v['k']=='gen' or v.get('dk') else '')
        if v.get('tag'):jobs['tag_'+key(v['tag'])]='m=tag&t='+urllib.parse.quote(v['tag'])
    plan.append(dict(vo=vo,vis=vis,L=L,items=items))
json.dump(list(jobs.items()),open(f'{W}/ovjobs.json','w'))
run(f"cd {HERE} && node shot.cjs {W}/ovjobs.json {W}/ov")
segs=[]
for i,p in enumerate(plan):
    if os.environ.get('JOINONLY') and os.path.exists(f'{W}/seg/{MODE}_{i:02d}.mp4'):
        segs.append((f'{W}/seg/{MODE}_{i:02d}.mp4',p['L']));continue
    vis=p['vis'];tw=sum(v['w'] for v in vis);parts=[]
    for j,v in enumerate(vis):
        Lj=p['L']*v['w']/tw+(XF if j<len(vis)-1 else 0)
        raw=f'{W}/seg/{MODE}_{i:02d}_{j}_raw.mp4';o=f'{W}/seg/{MODE}_{i:02d}_{j}.mp4'
        if v['k']=='img':render_img(v,Lj,raw)
        elif v['k']=='gen':
            subprocess.run(['node',os.path.join(HERE,'monitor.cjs'),v['qs'],f'{Lj:.3f}',raw],check=True,env=dict(os.environ,PAGE=v['page']),stdin=subprocess.DEVNULL)
        elif v['k']=='clip':
            m=os.path.join(MED,v['f']);sd=dur(m);sp=(Lj/(sd-v['o']-0.05)) if v.get('full') else max(1.0,Lj/(sd-v['o']-0.05))
            run(f"ffmpeg -v error -y -i {m} -vf \"trim=start={v['o']},setpts=PTS-STARTPTS,setpts={sp:.4f}*PTS,fps={FPS},scale={FW}:{FH}:flags=lanczos,trim=duration={Lj:.3f},setpts=PTS-STARTPTS\" -an -r {FPS} -c:v libx264 -crf 16 {raw}")
        else:
            m=shot(v['s']);sd=dur(m);sp=max(1.0,Lj/(sd-v['o']-0.1))
            run(f"ffmpeg -v error -y -i {m} -vf \"trim=start={v['o']},setpts=PTS-STARTPTS,setpts={sp:.4f}*PTS,trim=duration={Lj:.3f},setpts=PTS-STARTPTS\" -r {FPS} -c:v libx264 -crf 16 {raw}")
        ov=[f"-i {W}/ov/{bk(v)}.png"]+([f"-i {W}/ov/tag_{key(v['tag'])}.png"] if v.get('tag') else [])
        fc="[0:v][1:v]overlay=0:0[a]"+(";[a][2:v]overlay=0:0:enable='gte(t,0.25)'[b]" if v.get('tag') else '')
        run(f"ffmpeg -v error -y -i {raw} {' '.join(ov)} -filter_complex \"{fc}\" -map {'[b]' if v.get('tag') else '[a]'} -t {Lj:.3f} -r {FPS} -c:v libx264 -crf 16 -pix_fmt yuv420p {o}")
        parts.append((o,Lj))
    cur,acc=parts[0];
    for k,(s,Lk) in enumerate(parts[1:],1):
        nxt=f'{W}/seg/{MODE}_{i:02d}_j{k}.mp4'
        run(f"ffmpeg -v error -y -i {cur} -i {s} -filter_complex \"[0:v][1:v]xfade=transition=fade:duration={XF}:offset={acc-XF:.3f},format=yuv420p[v]\" -map [v] -c:v libx264 -crf 16 {nxt}")
        cur=nxt;acc+=Lk-XF
    o=f'{W}/seg/{MODE}_{i:02d}.mp4';ins=[f"-i {cur}"];fil=[];src='[0:v]'
    for k,(n,a,b) in enumerate(p['items']):
        j=k+1
        if n.startswith('card_'):
            ins.append(f"-loop 1 -t {p['L']:.3f} -i {W}/ov/{n}.png")
            fil.append(f"[{j}:v]format=rgba,fade=t=in:st={a:.3f}:d=0.35:alpha=1[c{j}]");fil.append(f"{src}[c{j}]overlay=0:0:enable='gte(t,{a:.3f})'[o{j}]")
        else:
            ins.append(f"-i {W}/ov/{n}.png");fil.append(f"{src}[{j}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[o{j}]")
        src=f'[o{j}]'
    fil.append(f"{src}format=yuv420p[v]")
    run(f"ffmpeg -v error -y {' '.join(ins)} -filter_complex \"{';'.join(fil)}\" -map [v] -t {p['L']:.3f} -r {FPS} -c:v libx264 -crf 16 {o}")
    segs.append((o,p['L']))
acc=segs[0][1];chain=[];prev='[0:v]'
for k,(s,L) in enumerate(segs[1:],1):
    chain.append(f"{prev}[{k}:v]xfade=transition=fade:duration={XF}:offset={acc-XF:.3f}[x{k}]");prev=f'[x{k}]';acc+=L-XF
cur=f'{W}/seg/{MODE}_joined.mp4'
run(f"ffmpeg -v error -y {' '.join('-i '+s for s,L in segs)} -filter_complex \"{';'.join(chain)};{prev}format=yuv420p[v]\" -map [v] -c:v libx264 -crf 16 {cur}")
starts=[];t=0
for k,(s,L) in enumerate(segs):starts.append(t+PAD_IN);t+=L-XF
total=dur(cur)
ai=' '.join(f"-i {VO}/{p['vo']}.wav" for p in plan)
af=';'.join(f"[{k}:a]adelay={int(starts[k]*1000)}|{int(starts[k]*1000)}[a{k}]" for k in range(len(plan)))
mix=''.join(f'[a{k}]' for k in range(len(plan)));n=len(plan)
hb=f"-f lavfi -i \"aevalsrc='0.5*sin(2*PI*55*t)*(exp(-pow(mod(t,0.8333)-0.05,2)/0.0006)+0.7*exp(-pow(mod(t,0.8333)-0.27,2)/0.0006))':s=48000:d={total:.2f}\" -f lavfi -i \"anoisesrc=c=brown:a=0.02:d={total:.2f}:r=48000\""
run(f"ffmpeg -v error -y {ai} {hb} -filter_complex \"{af};{mix}amix=inputs={n}:normalize=0[vo];[{n}:a]lowpass=f=160,volume=0.18[hb];[{n+1}:a]lowpass=f=300,volume=0.5[rt];[hb][rt]amix=inputs=2:normalize=0,afade=t=out:st={total-1.2:.2f}:d=1.2[bed];[vo][bed]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]\" -map [a] -ar 48000 -ac 2 -t {total:.2f} {W}/{MODE}_audio.wav")
final=f'{W}/IHPN-UK-blood-pressure-{MODE}.mp4'
run(f"ffmpeg -v error -y -i {cur} -i {W}/{MODE}_audio.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest {final}")
print('done',final,round(total,1))
