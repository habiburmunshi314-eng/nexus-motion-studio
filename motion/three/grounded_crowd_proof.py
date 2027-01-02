from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import json,hashlib,base64,time,os
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/'output'/'grounded_crowd_lab';out.mkdir(parents=True,exist_ok=True)
records=json.loads((ROOT/'vendor/ara-human/profile_tests/crowd_manifest.json').read_text())['actors']
assert len(set(r['id'] for r in records))==len(records)
for r in records:assert hashlib.sha256((ROOT/'vendor/ara-human/profile_tests'/(r['id']+'.glb')).read_bytes()).hexdigest()==r['sha256']
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
rows=[];errors=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort());p.on('pageerror',lambda e:(errors.append(str(e)),print('ERROR',e,flush=True)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  p.goto(origin+'grounded_crowd.html',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=240000)
  for i,v in [(0,0),(30,0),(60,1),(90,2)]:
   t=time.monotonic();r=p.evaluate('([i,v])=>window.frame(i,v)',[i,v]);(out/f'{i:03d}.jpg').write_bytes(base64.b64decode(r.pop('image')));r['seconds']=time.monotonic()-t;rows.append(r);print('sample',i,'min gap',r['minSpacing'],'actors',len(r['actors']),'seconds',r['seconds'],flush=True)
  b.close()
finally:server.shutdown();server.server_close()
(out/'manifest.json').write_text(json.dumps({'frames':rows,'errors':errors},indent=2))
sheet=Image.new('RGB',(4*270,480))
for i,k in enumerate([0,30,60,90]):sheet.paste(Image.open(out/f'{k:03d}.jpg').resize((270,480)),(i*270,0))
sheet.save(out/'contact.jpg',quality=94)
assert not errors and len(rows)==4
for r in rows:
 assert r['minSpacing']>=.75 and len(r['actors'])==len(records)
 for x in r['actors']:
  for s in x['sole'].values():
   if s['phase']=='PLANTED':assert abs(s['minGap'])<=.035,s
assert all(x['contactCount']>=2 for x in rows[-1]['actors'])
print('max planted error',max(abs(s['minGap']) for r in rows for x in r['actors'] for s in x['sole'].values() if s['phase']=='PLANTED'),'actual IK correction count',sum(len(x.get('corrections',[])) for r in rows for x in r['actors']),flush=True)
