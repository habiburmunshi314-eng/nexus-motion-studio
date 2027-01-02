"""Rendered civilian vehicle and actual tire clearance proof. No named driver."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import base64,os,json,math,time
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/'output'/'dune_vehicle_lab';out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
rows=[];errors=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  p.goto(origin+'dune_vehicle_scene.html',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=120000)
  for i,view in [(0,0),(15,0),(30,1),(60,1),(90,2),(120,2)]:
   t=time.monotonic();r=p.evaluate('([i,v])=>window.frame(i,v)',[i,view]);(out/f'{i}.jpg').write_bytes(base64.b64decode(r.pop('jpeg')));r['seconds']=time.monotonic()-t;rows.append(r);print(json.dumps(r),flush=True)
  b.close()
finally:server.shutdown();server.server_close()
(out/'manifest.json').write_text(json.dumps({'rows':rows,'errors':errors},indent=2))
assert not errors and len(rows)==6
assert rows[0]['speed']<.3 and all(r['gear']==1 for r in rows)
assert math.dist(rows[0]['position'],rows[-1]['position'])>4
assert all(b['position'][2]<a['position'][2] for a,b in zip(rows,rows[1:]))
assert 1 < max(r['speed'] for r in rows) < 15 and max(r['hullContact'] for r in rows)<.10
assert all(r['meshError']<=1e-5 for r in rows)
assert all(min(t['actualMinGap'] for t in r['tires'])>-.10 for r in rows)
assert all(r['groundContacts']==4 for r in rows)
assert max(abs(t['steer']) for r in rows for t in r['tires'])>.02
assert max(abs(t['rotation']) for r in rows for t in r['tires'])>1
sheet=Image.new('RGB',(810,960))
for j,r in enumerate(rows):sheet.paste(Image.open(out/f"{r['frame']}.jpg").resize((270,480)),((j%3)*270,(j//3)*480))
sheet.save(out/'contact.jpg',quality=94)
