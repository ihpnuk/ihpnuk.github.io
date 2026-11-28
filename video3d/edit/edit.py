# Builds the Reel and the website video from rendered shots, voice lines and overlays.
# python3 edit.py WORKDIR reel|web
import json,os,subprocess,sys,re,urllib.parse,glob
W=sys.argv[1];MODE=sys.argv[2];HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(HERE,'..','out');VO=os.path.join(W,'vo');os.makedirs(f'{W}/ov',exist_ok=True);os.makedirs(f'{W}/seg',exist_ok=True)
def run(c):subprocess.run(c,shell=True,check=True)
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
caps={
1:["Inside your <em>arteries</em>","right now","blood is <em>rushing</em> past"],
2:["Every <em>heartbeat</em>","pushes it against","the walls of your <em>arteries</em>","That push is your","<em>blood pressure</em>"],
3:["When the push","stays <em>too high</em>","it puts extra <em>strain</em>","on your blood vessels","your <em>heart</em>","<em>brain</em>, <em>kidneys</em> and <em>eyes</em>"],
4:["High blood pressure","usually has <em>no symptoms</em>","You can feel","completely <em>fine</em>"],
5:["The only way to know:","get it <em>checked</em>","at a <em>pharmacy</em>","or your <em>GP surgery</em>"],
6:["<em>Black African</em> or","<em>Black Caribbean</em> background?","Your risk is <em>higher</em>","Know your <em>numbers</em>"],
8:["A reading has","<em>two numbers</em>"],
}
REEL=[(1,'fly',None),(2,'pulse',None),(3,'high',None),(4,'calm',None),(5,'back',None),(6,'wall',None),(7,'fly','end&s=reel&c=1')]
WEB=[(1,'fly',None),(2,'pulse',None),(3,'high',None),(4,'calm',None),
     (8,'back','nums&s=1'),(9,'back','nums&s=1'),(10,'back','nums&s=1'),(11,'back','nums&s=2'),
     (12,'wall','risk&s=1'),(13,'wall','risk&s=2'),(14,'calm','tips'),(15,'fly','check'),(16,'pulse','disc'),(17,'fly','end&s=web&c=1')]
TL=REEL if MODE=='reel' else WEB
# overlays
jobs=[];plan=[]
for i,(ln,sh,card) in enumerate(TL):
    d=dur(f'{VO}/l{ln}.wav');L=PAD_IN+d+PAD_OUT
    items=[]
    if card:
        n='card_'+re.sub('[^a-z0-9]','_',card);jobs.append([n,'m='+card.replace('&s','&s')]);items.append((n,0,L))
    else:
        jobs.append(['base','m=base']);items.append(('base',0,L))
        cs=caps[ln];plain=[re.sub('<[^>]+>','',c) for c in cs];tot=sum(len(p) for p in plain);t=PAD_IN
        for k,c in enumerate(cs):
            seglen=d*len(plain[k])/tot;n=f'cap_{ln}_{k}';jobs.append([n,'m=cap&t='+urllib.parse.quote(c)])
            items.append((n,t,(t+seglen) if k<len(cs)-1 else L-0.1));t+=seglen
    plan.append(dict(ln=ln,shot=sh,L=L,items=items,card=bool(card)))
json.dump(jobs,open(f'{W}/ovjobs.json','w'))
run(f"cd {HERE} && node shot.cjs {W}/ovjobs.json {W}/ov")
# segments
segs=[]
for i,p in enumerate(plan):
    o=f'{W}/seg/{MODE}_{i:02d}.mp4';segs.append((o,p['L']))
    ins=[];fil=[]
    if p['shot']=='end':
        base=f"color=c=white:s=1080x1920:r={FPS}:d={p['L']:.3f}"
        ins.append(f"-f lavfi -i {base}")
        src='[0:v]'
    else:
        m=shot(p['shot']);sd=dur(m);sp=max(1.0,p['L']/(sd-0.1))
        ins.append(f"-i {m}");blur=',gblur=sigma=9,eq=brightness=-0.05' if p['card'] else ''
        fil.append(f"[0:v]setpts={sp:.4f}*PTS,trim=duration={p['L']:.3f},setpts=PTS-STARTPTS{blur}[b0]");src='[b0]'
    for k,(n,a,b) in enumerate(p['items']):
        ins.append(f"-i {W}/ov/{n}.png");j=k+1
        fil.append(f"{src}[{j}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[o{j}]");src=f'[o{j}]'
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
ai=' '.join(f"-i {VO}/l{p['ln']}.wav" for p in plan)
af=';'.join(f"[{k}:a]adelay={int(starts[k]*1000)}|{int(starts[k]*1000)}[a{k}]" for k in range(len(plan)))
mix=''.join(f'[a{k}]' for k in range(len(plan)))
hb=f"-f lavfi -i \"aevalsrc='0.5*sin(2*PI*55*t)*(exp(-pow(mod(t,0.8333)-0.05,2)/0.0006)+0.7*exp(-pow(mod(t,0.8333)-0.27,2)/0.0006))':s=48000:d={total:.2f}\" -f lavfi -i \"anoisesrc=c=brown:a=0.02:d={total:.2f}:r=48000\""
n=len(plan)
run(f"ffmpeg -v error -y {ai} {hb} -filter_complex \"{af};{mix}amix=inputs={n}:normalize=0[vo];[{n}:a]lowpass=f=160,volume=0.22[hb];[{n+1}:a]lowpass=f=300,volume=0.5[rt];[hb][rt]amix=inputs=2:normalize=0,afade=t=out:st={total-1.2:.2f}:d=1.2[bed];[vo][bed]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]\" -map [a] -ar 48000 -ac 2 -t {total:.2f} {W}/{MODE}_audio.wav")
final=f'{W}/IHPN-UK-blood-pressure-{MODE}.mp4'
run(f"ffmpeg -v error -y -i {cur} -i {W}/{MODE}_audio.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest {final}")
print('done',final,round(total,1))
