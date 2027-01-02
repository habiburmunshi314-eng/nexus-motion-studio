import base64,json,os,sys
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}/'
data=[];err=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for style,seed in [('push',671492),('arc',1043709334),('pull',172394831)]:
   p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1)
   p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:(err.append(str(e)),print(e,flush=True)));p.on('console',lambda m:err.append(m.text) if m.type=='error' else None)
   p.goto(origin+'tevy_mountain_rail_scene.html?variant=stands&style='+style+'&light=day&seed='+str(seed),wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=180000)
   for n in (0,35,71,107):
    row=p.evaluate('n=>window.frame(n)',n);(out/f'{style}_{seed}_{n}.jpg').write_bytes(base64.b64decode(row.pop('jpeg')));print(row,flush=True);data.append(row)
   (out/f'{style}_{seed}_ticks.json').write_text(json.dumps(p.evaluate('window.railEvidence()'),indent=2));p.close()
  b.close()
finally:srv.shutdown();srv.server_close()
assert not err,err
(out/'manifest.json').write_text(json.dumps(data,indent=2))
