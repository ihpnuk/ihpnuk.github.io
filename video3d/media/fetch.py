# Searches Wikimedia Commons for freely licensed images/videos and saves previews + licence info.
import json,os,re,urllib.request,urllib.parse,time
H={'User-Agent':'IHPNUK-media-fetch/1.0 (educational video; github.com/ihpnuk)'}
D=os.path.dirname(os.path.abspath(__file__));Q=json.load(open(f'{D}/q.json'))
API='https://commons.wikimedia.org/w/api.php'
def get(u):
    time.sleep(1.5)
    for i in range(5):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read()
        except Exception as e:print('retry',u[:90],e);time.sleep(8*(i+1))
def api(**p):
    p.update(format='json');return json.loads(get(API+'?'+urllib.parse.urlencode(p)))
out=os.path.join(D,'c');os.makedirs(out,exist_ok=True);man=[]
for tag,cfg in Q['search'].items():
    r=api(action='query',generator='search',gsrsearch=cfg['q'],gsrnamespace=6,gsrlimit=cfg.get('n',8),prop='imageinfo',iiprop='url|size|mime|extmetadata',iiurlwidth=cfg.get('w',900))
    for k,pg in enumerate(sorted((r.get('query') or {}).get('pages',{}).values(),key=lambda x:x.get('index',0))):
        ii=pg['imageinfo'][0];m=ii.get('extmetadata',{})
        lic=m.get('LicenseShortName',{}).get('value','');art=re.sub('<[^>]+>','',m.get('Artist',{}).get('value',''))[:120]
        ok=('png' in ii['mime'] or 'jpeg' in ii['mime']) and any(x in lic for x in ['CC0','Public domain','Public Domain','PD','CC BY 2','CC BY 3','CC BY 4','CC BY-SA'])
        rec=dict(tag=tag,i=k,title=pg['title'],lic=lic,artist=art,w=ii.get('width'),h=ii.get('height'),mime=ii['mime'],url=ii['url'],page=ii.get('descriptionurl'),dur=ii.get('duration'))
        man.append(rec)
        if not ok:continue
        fn=f'{out}/{tag}_{k}'
        if ii['mime'].startswith('image'):
            b=get(ii.get('thumburl') or ii['url']);ext='.jpg' if 'jpeg' in (ii.get('thumbmime') or ii['mime']) else '.png'
            if b:open(fn+ext,'wb').write(b);rec['file']=fn+ext
        elif ii['mime'].startswith('video') and ii.get('size',0)<cfg.get('maxbytes',80e6):
            b=get(ii['url'])
            if b:open(fn+'.'+ii['url'].rsplit('.',1)[-1],'wb').write(b);rec['file']=fn
for tag,t in Q.get('files',{}).items():
    r=api(action='query',titles=t,prop='imageinfo',iiprop='url|size|mime|extmetadata',iiurlwidth=1920)
    pg=list(r['query']['pages'].values())[0]
    if 'imageinfo' not in pg:print('missing',t);continue
    ii=pg['imageinfo'][0];m=ii.get('extmetadata',{})
    rec=dict(tag=tag,title=t,lic=m.get('LicenseShortName',{}).get('value',''),artist=re.sub('<[^>]+>','',m.get('Artist',{}).get('value',''))[:120],w=ii.get('width'),h=ii.get('height'),mime=ii['mime'],url=ii['url'],page=ii.get('descriptionurl'))
    b=get(ii['url'] if ii['mime'].startswith('video') else (ii.get('thumburl') or ii['url']))
    ext=(ii.get('thumburl') or ii['url']).rsplit('.',1)[-1] if not ii['mime'].startswith('video') else ii['url'].rsplit('.',1)[-1]
    if b:open(f'{out}/F_{tag}.{ext}','wb').write(b);rec['file']=f'F_{tag}.{ext}'
    man.append(rec)
json.dump(man,open(f'{D}/manifest.json','w'),indent=1)
print(len(man),'records')
