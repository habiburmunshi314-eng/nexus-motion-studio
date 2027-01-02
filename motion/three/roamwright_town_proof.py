"""Actual original town layouts, depth-contact and fixed-camera movement.
Requires existing quality asset provisioner, Tevy trees and pinned MIT subset."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import base64,json,time,os,numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/'output/roamwright_town_lab';out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
rows=[];errors=[];metas=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  for seed,steps in [(671492,[(0,0,True),(90,0,True),(90,1,False),(120,2,False)]),(191492,[(0,0,True),(120,2,False)])]:
   p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:(errors.append(str(e)),print('ERROR',e,flush=True)));p.on('console',lambda m:(errors.append(m.text),print('CONSOLE',m.text,flush=True)) if m.type=='error' else None)
   p.goto(origin+f'roamwright_town.html?seed={seed}',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=240000);meta=p.evaluate('window.meta');metas.append(meta);print('META',meta,flush=True)
   for n,v,fixed in steps:
    t=time.monotonic();r=p.evaluate('([n,v,f])=>window.frame(n,v,f)',[n,v,fixed]);name=f'{seed}-{n}-{v}.jpg';(out/name).write_bytes(base64.b64decode(r.pop('jpeg')));r.update(name=name,seed=seed,seconds=time.monotonic()-t);rows.append(r);print('FRAME',r,flush=True)
   p.close()
  b.close()
finally:server.shutdown();server.server_close()
a=np.array(Image.open(out/rows[0]['name']),dtype='int16');b=np.array(Image.open(out/rows[1]['name']),dtype='int16');pct=float((np.max(abs(a-b),axis=2)>10).mean()*100)
(out/'manifest.json').write_text(json.dumps(dict(rows=rows,meta=metas,errors=errors,fixed_camera_motion_pct=pct),indent=2))
assert not errors and len(rows)==6 and rows[0]['pos']==rows[1]['pos'] and pct>.15
for m in metas:
 assert len(m['houses'])==8 and len(m['goods'])==4 and m['checks']['footprints']==32 and m['checks']['maxDoorError']<.025 and m['checks']['minHouseGap']>.7 and m['checks']['barrelError']<.04
assert [h['kind'] for h in metas[0]['houses']]!=[h['kind'] for h in metas[1]['houses']]
sheet=Image.new('RGB',(810,960))
for i,r in enumerate(rows):sheet.paste(Image.open(out/r['name']).resize((270,480)),((i%3)*270,(i//3)*480))
sheet.save(out/'contact.jpg',quality=94)
