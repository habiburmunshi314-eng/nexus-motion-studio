"""Actual pinned WebGL celestial sample proof; no soundtrack or external media."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright
import json,base64,time,os,sys,math
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/'output'/'planet_lab';out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
tests=[('terran',42),('ringed',73),('sun',55),('orbit',82)]
if len(sys.argv)>1:tests=[(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 42)]
allrows=[];errors=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  for preset,seed in tests:
   p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort());p.on('pageerror',lambda e:(errors.append(str(e)),print('ERROR',e,flush=True)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
   p.goto(origin+f'planet_scene.html?preset={preset}&seed={seed}',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=360000)
   rows=[];paths=[]
   for i in [0,30,60,90]:
    t=time.monotonic();r=p.evaluate('i=>window.frame(i)',i);path=out/f'{preset}_{seed}_{i:03d}.jpg';path.write_bytes(base64.b64decode(r.pop('jpeg')));paths.append(path);r['seconds']=time.monotonic()-t;rows.append(r);print('RENDER',r,flush=True)
   p.close()
   assert all(r['stats']['planets']==(2 if preset=='orbit' else 1) and r['stats']['pending']==0 and r['stats']['impostors']==0 for r in rows)
   im0,im1=[np.array(Image.open(f),dtype=np.float32) for f in (paths[0],paths[-1])];motion=float(np.mean(np.abs(im0-im1).mean(2)>6));print('motion',preset,motion,flush=True);assert motion>.01
   if preset=='orbit':assert min(x['moonDistance'] for x in rows)>1310 and math.dist(rows[0]['moon'],rows[-1]['moon'])>300
   allrows.append({'preset':preset,'seed':seed,'frames':rows,'motion_fraction':motion})
  b.close()
finally:server.shutdown();server.server_close()
(out/'manifest.json').write_text(json.dumps({'tests':allrows,'errors':errors},indent=2))
assert len(allrows)==len(tests) and not errors
sheet=Image.new('RGB',(4*270,len(tests)*480))
for row,(preset,seed) in enumerate(tests):
 for j,i in enumerate([0,30,60,90]):sheet.paste(Image.open(out/f'{preset}_{seed}_{i:03d}.jpg').resize((270,480)),(j*270,row*480))
sheet.save(out/'contact.jpg',quality=94)
