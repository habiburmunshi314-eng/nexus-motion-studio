"""Actual two-seed WebGL 3D environment proof, not a final video."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import os,base64,json,time,math
from PIL import Image
import numpy as np
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/'output'/'dune_lab';out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
rows=[];errors=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort());p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  p.goto(origin+'dune_scene.html',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=120000)
  for seed in (715,1291):
   meta=p.evaluate('seed=>window.setup(seed)',seed);print('world',meta,flush=True);prev=None
   for i in (0,30,60,90):
    st=time.monotonic();r=p.evaluate('i=>window.frame(i)',i);f=out/f'{seed}_{i}.jpg';f.write_bytes(base64.b64decode(r.pop('jpeg')))
    im=Image.open(f);assert im.size==(540,960)
    a=np.asarray(im.resize((180,320)),dtype=np.int16);assert a.std()>5
    r['motionFraction']=float(np.mean(np.max(np.abs(a-prev),axis=2)>6)) if prev is not None else None;prev=a
    r['seconds']=time.monotonic()-st;rows.append(r);print(json.dumps(r),flush=True)
  b.close()
finally:server.shutdown();server.server_close()
(out/'manifest.json').write_text(json.dumps({'rows':rows,'errors':errors},indent=2))
assert not errors and len(rows)==8
for seed in (715,1291):
 a=[r for r in rows if r['seed']==seed]
 assert math.dist(a[0]['position'],a[-1]['position'])>8 and min(r['clearance'] for r in a)>2 and a[0]['heightSpan']>8 and max(r['motionFraction'] or 0 for r in a)>.03
sheet=Image.new('RGB',(1080,960))
for j,r in enumerate(rows):sheet.paste(Image.open(out/f"{r['seed']}_{r['frame']}.jpg").resize((270,480)),((j%4)*270,(j//4)*480))
sheet.save(out/'contact.jpg',quality=94)
