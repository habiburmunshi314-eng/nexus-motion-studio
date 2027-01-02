"""Render 10 representative frames through actual NEXUS route, not camera-only mock."""
import base64,json,os,sys,time
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
from shard_contract import segments
from scene_route import route_world_key
ROOT=Path(__file__).resolve().parent
plan=json.loads(Path(sys.argv[1]).read_text());out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}/'
rows=[];errors=[]
try:
 with sync_playwright() as w:
  br=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=br.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(origin+'stationary_route.html',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=180000)
  for n in [0,35,96,97,127,144,145,160,174,204]:
   s=next(segments(plan,n,n+1,route_world_key));q=s['q'];meta=p.evaluate('q=>window.setup(q)',q)
   r=p.evaluate('([q,i,o])=>window.drawFrame(q,i,o)',[q,s['start'],s['offset']]);r['visibility']=p.evaluate('window.measureCameraVisibility()')
   (out/f'frame_{n:03d}.jpg').write_bytes(base64.b64decode(r.pop('jpeg')));print(n,r['cameraProof'],r['visibility'],flush=True);rows.append(r)
   if errors or r['visibility']['ratio']<.90:raise ValueError('Directed actor visibility failed')
  br.close()
finally:srv.shutdown();srv.server_close()
(out/'manifest.json').write_text(json.dumps(dict(rows=rows,errors=errors),indent=2))
assert not errors
