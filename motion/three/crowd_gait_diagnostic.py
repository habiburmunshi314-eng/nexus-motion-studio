from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
import json,os,time,sys
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/'output/crowd_gait_diagnostic';out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
rows=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox'])
  p=b.new_page(viewport={'width':540,'height':960});p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort());p.on('pageerror',lambda e:print('ERROR',e,flush=True))
  p.goto(origin+'crowd_gait_diagnostic.html'+('?single=1' if '--single' in sys.argv else ''),wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=240000)
  total=150 if '--single' in sys.argv else 97
  for lo in range(0,total,10):
   r=p.evaluate('([a,b])=>window.validateWindow(a,b)',[lo,min(lo+10,total)]);rows.append(r);print('WINDOW',json.dumps(r),flush=True);(out/('single_continuous.json' if '--single' in sys.argv else 'continuous.json')).write_text(json.dumps(rows,indent=2))
   if r['errors'] or r['maxGap']>(.03 if '--single' in sys.argv else .035) or (r['minSpacing'] is not None and r['minSpacing']<.75):raise ValueError('Actual continuous gait gate failed')
  b.close()
finally:server.shutdown();server.server_close()
