"""10–15 actual rendered samples; all intervening physics ticks retained."""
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
  p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1)
  p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:(err.append(str(e)),print('PAGE ERROR:',e,flush=True)));p.on('console',lambda m:err.append(m.text) if m.type=='error' else None)
  p.goto(origin+'road_vehicle_scene.html?seed='+str(int(sys.argv[2]) if len(sys.argv)>2 else 671492)+'&mode='+('drive' if len(sys.argv)>3 and sys.argv[3]=='drive' else 'brake'),wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=180000)
  for j,f in enumerate([0,15,30,45,60,75,90,110,130,150] if os.getenv('NEXUS_ROAD_SHORT_PROOF')=='1' else [0,12,25,38,52,65,78,90,105,120,135,150]):
   row=p.evaluate('([f,v])=>window.frame(f,v)',[f,j%3]);(out/f'frame_{f:03}.jpg').write_bytes(base64.b64decode(row.pop('jpeg')));print(f,row,flush=True);data.append(row)
  ticks=p.evaluate('window.motionEvidence()');(out/'ticks.json').write_text(json.dumps(ticks,indent=2));assert len(ticks)==151
  b.close()
finally:srv.shutdown();srv.server_close()
assert not err,err
(out/'manifest.json').write_text(json.dumps(data,indent=2))
