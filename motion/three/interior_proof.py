from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import json,time,os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent;seed=int(os.getenv('NEXUS_INTERIOR_SEED','184'));out=ROOT.parent/'output'/('interior_lab' if seed==184 else 'interior_lab_'+str(seed));out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
rows=[];errors=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort());p.on('pageerror',lambda e:(errors.append(str(e)),print('ERROR',e,flush=True)));p.on('console',lambda m:print(m.text[:200],flush=True) if m.type=='info' else errors.append(m.text) if m.type=='error' else None)
  p.goto(origin+'interior_scene.html?seed='+str(seed),wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=360000)
  for n,i in [(0,0),(0,30),(0,60),(1,60),(2,90),(3,90),(4,120),(5,150)]:
   t=time.monotonic();r=p.evaluate('([n,i,u])=>window.frame(n,i,u)',[n,i,0 if n==0 else .5]);p.screenshot(path=str(out/f'{n}_{i:03d}.jpg'),type='jpeg',quality=94,timeout=120000);r['seconds']=time.monotonic()-t;rows.append(r);print('RENDER',r,flush=True)
  b.close()
finally:server.shutdown();server.server_close()
(out/'manifest.json').write_text(json.dumps({'frames':rows,'errors':errors},indent=2))
fs=[out/f'{n}_{i:03d}.jpg' for n,i in [(0,0),(0,30),(0,60),(1,60),(2,90),(3,90),(4,120),(5,150)]];sheet=Image.new('RGB',(4*270,2*480))
for j,f in enumerate(fs):sheet.paste(Image.open(f).resize((270,480)),(j%4*270,j//4*480))
sheet.save(out/'contact.jpg',quality=94)
a,b=[np.array(Image.open(f),dtype=np.float32) for f in fs[:2]];changed=np.mean(np.abs(a-b).mean(2)>6);print('fixed-camera moving pixels',changed);assert changed>.005
assert not errors and len(rows)==8 and all(r['clearance']>=.15 and r['shaderError'] is None for r in rows)
