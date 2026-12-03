# Builds the Reel and the website video from rendered shots, voice lines and overlays.
# python3 edit.py WORKDIR reel|web
import json,os,subprocess,sys,re,urllib.parse,glob
W=sys.argv[1];MODE=sys.argv[2];HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(HERE,'..','out');VO=os.path.join(W,'vo');os.makedirs(f'{W}/ov',exist_ok=True);os.makedirs(f'{W}/seg',exist_ok=True)
def run(c):subprocess.run(c.replace("ffmpeg ","ffmpeg -nostdin ",1),shell=True,check=True,stdin=subprocess.DEVNULL)
def dur(f):return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
FPS=30;PAD_IN=0.35;PAD_OUT=0.45
# shot masters at 30fps 1080x1920 with a gentle grade + vignette
def shot(name):
    m=f'{W}/shot_{name}.mp4'
    if os.path.exists(m):return m
    ch=sorted(glob.glob(f'{OUT}/{name}_*.mp4'))
    open(f'{W}/{name}.txt','w').write(''.join(f"file '{c}'\n" for c in ch))
    run(f"ffmpeg -v error -y -f concat -safe 0 -i {W}/{name}.txt -vf \"scale=1080:1920:flags=lanczos,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,eq=contrast=1.04:saturation=0.92:gamma=1.02,vignette=PI/5\" -c:v libx264 -crf 15 -pix_fmt yuv420p {m}")
    return m
E=lambda x:'<em>'+x+'</em>'
REEL=[
('v1','heart_beat',0,["Every "+E("heartbeat"),"pushes blood out","into your "+E("arteries")]),
('v2','fly',0,["That push against","the artery walls","is your "+E("blood pressure")]),
('v3','xsec_healthy',0,["Healthy arteries","are "+E("stretchy"),"They give a little","with every beat"]),
('v4','xsec_morph',0,["But when pressure","stays "+E("too high")+" for years","the walls get",E("stiff")+" and "+E("narrow"),"and "+E("fatty material"),"can build up"]),
('v5','heart_big',0,["Your heart has to",E("work harder"),"and your risk of",E("heart attack")+" or "+E("stroke"),"goes up"]),
('v6','calm',0,["Most people","feel "+E("nothing"),"It usually has",E("no symptoms")]),
('v7','pulse',0,[E("Black African")+" or",E("Black Caribbean")+" background?","Your risk is "+E("higher"),"Get checked at a",E("pharmacy")+" or "+E("GP surgery")]),
('l7','plaque',0,["Follow the",E("Igbo Healthcare"),E("Professionals Network"),E("IHPN-UK"),"Full video:",E("ihpnuk.github.io")],'end&s=reel&c=1'),
]
WEB=[
('v1','heart_beat',0,["Every "+E("heartbeat"),"pushes blood out","into your "+E("arteries")]),
('v8','heart_beat',2,["Each heartbeat has",E("two moments"),"As your heart "+E("squeezes"),"pressure "+E("peaks"),"The top number:",E("systolic")]),
('v9','heart_beat',5,["As your heart "+E("relaxes"),"pressure falls","to its "+E("lowest"),"The bottom number:",E("diastolic")]),
('v10','fly',0,[E("140/90")+" or higher","at a check","counts as "+E("high"),"At home:",E("135/85")+" or higher"]),
('v11','xsec_healthy',0,["Healthy arteries",E("stretch")+" with each beat","then "+E("spring back")]),
('v12','xsec_morph',0,["Years of high pressure",E("damage")+" artery walls","They lose","their "+E("stretchiness"),E("stiffer")+" and "+E("narrower"),"easier for "+E("fatty material"),"to build up"]),
('v13','plaque',0,["A narrowed artery","to the "+E("brain"),"blocked, or bursts","can cause a "+E("stroke"),"It can also harm","your "+E("kidneys")+" and "+E("eyes")]),
('v14','heart_big',0,["Your heart",E("works harder"),"and can become",E("enlarged"),"The good news:","it can be "+E("controlled"),"even "+E("reversed"),"when pressure comes down"]),
('v15','calm',0,["Why don't more people","know they have it?","It usually has",E("no symptoms"),"You can feel","completely "+E("fine")]),
('v16','pulse',0,["Clinic readings","can run "+E("high"),"if you're "+E("nervous"),"Your GP may ask you","to check "+E("at home"),"at least "+E("2 readings"),E("morning")+" and "+E("evening"),"over a few days"]),
('v17','xsec_stiff',0,["Higher risk:",E("getting older"),E("close relatives")+" with it",E("Black African")+",",E("Black Caribbean"),"or "+E("South Asian")+" background"]),
('v18','xsec_healthy',3,["Lowering it",E("even a little")+" helps","Cut down on "+E("salt"),E("150 minutes"),"of exercise a week","alcohol under "+E("14 units"),"and "+E("don't smoke")]),
('l15','heart_beat',4,[E("40 or over")+"?","Not checked","for "+E("5 years")+"?","Get checked at a",E("pharmacy")+" or "+E("GP surgery")]),
('l16','calm',3,["General information","not medical advice","Worried? Speak to","your "+E("GP")+" or "+E("pharmacist")]),
('l17','fly',3,["Follow the",E("Igbo Healthcare"),E("Professionals Network"),E("IHPN-UK"),"for more health guides"],'end&s=web&c=1'),
]
TL=REEL if MODE=='reel' else WEB
# overlays
jobs=[['base','m=base']];plan=[]
for i,row in enumerate(TL):
    vo,sh,off,cs=row[:4];end=row[4] if len(row)>4 else None
    d=dur(f'{VO}/{vo}.wav');L=PAD_IN+d+(2.4 if end else PAD_OUT)
    items=[('base',0,L)]
    plain=[re.sub('<[^>]+>','',c) for c in cs];tot=sum(len(p) for p in plain);t=PAD_IN
    for k,c in enumerate(cs):
        seglen=d*len(plain[k])/tot;n=f'cap_{vo}_{k}';jobs.append([n,'m=cap&t='+urllib.parse.quote(c)])
        items.append((n,t,(t+seglen) if k<len(cs)-1 else (PAD_IN+d+0.15 if end else L-0.1)));t+=seglen
    if end:
        n='card_'+re.sub('[^a-z0-9]','_',end);jobs.append([n,'m='+end]);items.append((n,L-2.2,L+1))
    plan.append(dict(vo=vo,shot=sh,off=off,L=L,items=items))
json.dump(jobs,open(f'{W}/ovjobs.json','w'))
run(f"cd {HERE} && node shot.cjs {W}/ovjobs.json {W}/ov")
# segments
segs=[]
for i,p in enumerate(plan):
    o=f'{W}/seg/{MODE}_{i:02d}.mp4';segs.append((o,p['L']))
    m=shot(p['shot']);sd=dur(m);avail=sd-p['off']-0.1;sp=max(1.0,p['L']/avail)
    ins=[f"-i {m}"];fil=[f"[0:v]trim=start={p['off']},setpts=PTS-STARTPTS,setpts={sp:.4f}*PTS,trim=duration={p['L']:.3f},setpts=PTS-STARTPTS[b0]"];src='[b0]'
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
# join with 0.3 s crossfades
XF=0.3;cur=segs[0][0];acc=segs[0][1]
for k,(s,L) in enumerate(segs[1:],1):
    nxt=f'{W}/seg/{MODE}_join{k:02d}.mp4'
    run(f"ffmpeg -v error -y -i {cur} -i {s} -filter_complex \"[0:v][1:v]xfade=transition=fade:duration={XF}:offset={acc-XF:.3f},format=yuv420p[v]\" -map [v] -c:v libx264 -crf 16 {nxt}")
    cur=nxt;acc+=L-XF
# audio: voice lines at their places + quiet original heartbeat bed (generated, no licence needed)
starts=[];t=0
for k,(s,L) in enumerate(segs):starts.append(t+PAD_IN);t+=L-XF
total=dur(cur)
ai=' '.join(f"-i {VO}/{p['vo']}.wav" for p in plan)
af=';'.join(f"[{k}:a]adelay={int(starts[k]*1000)}|{int(starts[k]*1000)}[a{k}]" for k in range(len(plan)))
mix=''.join(f'[a{k}]' for k in range(len(plan)))
hb=f"-f lavfi -i \"aevalsrc='0.5*sin(2*PI*55*t)*(exp(-pow(mod(t,0.8333)-0.05,2)/0.0006)+0.7*exp(-pow(mod(t,0.8333)-0.27,2)/0.0006))':s=48000:d={total:.2f}\" -f lavfi -i \"anoisesrc=c=brown:a=0.02:d={total:.2f}:r=48000\""
n=len(plan)
run(f"ffmpeg -v error -y {ai} {hb} -filter_complex \"{af};{mix}amix=inputs={n}:normalize=0[vo];[{n}:a]lowpass=f=160,volume=0.22[hb];[{n+1}:a]lowpass=f=300,volume=0.5[rt];[hb][rt]amix=inputs=2:normalize=0,afade=t=out:st={total-1.2:.2f}:d=1.2[bed];[vo][bed]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]\" -map [a] -ar 48000 -ac 2 -t {total:.2f} {W}/{MODE}_audio.wav")
final=f'{W}/IHPN-UK-blood-pressure-{MODE}.mp4'
run(f"ffmpeg -v error -y -i {cur} -i {W}/{MODE}_audio.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest {final}")
print('done',final,round(total,1))
