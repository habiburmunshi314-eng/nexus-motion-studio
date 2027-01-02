import base64,json,os,sys
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}/'
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for seed in (671492,1732887418):
   p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1)
   p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:print('ERROR',e,flush=True));p.on('console',lambda m:print(m.text,flush=True) if m.type in ('error','log','warning') else None)
   p.goto(origin+'steam_rail_scene.html?seed='+str(seed),wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=180000)
   data=[]
   for n,view in [(0,0),(37,1),(75,2),(112,3),(150,0)]:
    row=p.evaluate('([n,v])=>window.frame(n,v)',[n,view]);(out/f'{seed}_{n}.jpg').write_bytes(base64.b64decode(row.pop('jpeg')));print(seed,n,row['speed'],row['wheels'],flush=True);data.append(row)
   (out/f'{seed}_frames.json').write_text(json.dumps(data,indent=2));(out/f'{seed}_ticks.json').write_text(json.dumps(p.evaluate('window.motionEvidence()'),indent=2));p.close()
  b.close()
finally:srv.shutdown();srv.server_close()
