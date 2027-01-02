from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import base64,json,time,os,numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/'output/moss_forest_candidate';out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
rows=[];errors=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:(errors.append(str(e)),print('ERROR',e,flush=True)));p.on('console',lambda m:(errors.append(m.text),print('CONSOLE',m.text,flush=True)) if m.type=='error' else None)
  p.goto(origin+'tevy_forest_proof.html?moss=1',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=240000);meta=p.evaluate('window.meta');print('META',meta,flush=True)
  for n,v in [(0,0),(30,0),(60,1),(90,2)]:
   t=time.monotonic();r=p.evaluate('([n,v])=>window.frame(n,v)',[n,v]);(out/f'{n}.jpg').write_bytes(base64.b64decode(r.pop('jpeg')));r['seconds']=time.monotonic()-t;rows.append(r);print('FRAME',r,flush=True)
  b.close()
finally:server.shutdown();server.server_close()
a=np.array(Image.open(out/'0.jpg'),dtype='int16');b=np.array(Image.open(out/'30.jpg'),dtype='int16');pct=float((np.max(abs(a-b),axis=2)>10).mean()*100)
(out/'manifest.json').write_text(json.dumps(dict(rows=rows,meta=meta,errors=errors,fixed_camera_motion_pct=pct),indent=2))
assert not errors and len(rows)==4 and rows[0]['pos']==rows[1]['pos'] and pct>.25 and meta['tevyTrees']>=100 and meta['tevyFerns']>=25 and meta['tevyAnchorError']<=.026 and all(meta['tevyLODs']) and meta['tevyWindVertices']>10000
sheet=Image.new('RGB',(1080,1920))
for i,x in enumerate(rows):sheet.paste(Image.open(out/f"{x['frame']}.jpg"),((i%2)*540,(i//2)*960))
sheet.save(out/'contact.jpg',quality=94)
