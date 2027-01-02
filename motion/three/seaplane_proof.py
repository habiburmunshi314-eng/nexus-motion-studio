from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import json,base64,time,os
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/'output'/'seaplane_lab';out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
rows=[];errors=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.on('pageerror',lambda e:(errors.append(str(e)),print('error',e,flush=True)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort())
  p.goto(origin+'seaplane_proof.html',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=120000)
  for i,view in [(0,0),(15,0),(30,1),(45,1),(60,2),(75,2)]:
   start=time.monotonic();r=p.evaluate('([i,v])=>window.frame(i,v)',[i,view]);(out/f'{i:03d}.jpg').write_bytes(base64.b64decode(r.pop('image')));r['render_seconds']=time.monotonic()-start;repeat=p.evaluate('([i,v])=>window.frame(i,v)',[i,view]);repeat.pop('image');assert all(r[k]==repeat[k] for k in repeat),'Repeat frame changed';rows.append(r);print(r,flush=True)
  b.close()
finally:server.shutdown();server.server_close()
(out/'manifest.json').write_text(json.dumps({'frames':rows,'errors':errors},indent=2))
sheet=Image.new('RGB',(3*270,2*480))
for j,i in enumerate([0,15,30,45,60,75]):sheet.paste(Image.open(out/f'{i:03d}.jpg').resize((270,480)),(j%3*270,j//3*480))
sheet.save(out/'contact.jpg',quality=92)
assert not errors and len(rows)==6 and rows[-1]['position'][2]-rows[0]['position'][2]>80 and min(r['clearance'] for r in rows)>5
