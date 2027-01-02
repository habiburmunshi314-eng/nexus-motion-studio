import json,os,sys
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}/'
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  p=b.new_page(viewport={'width':300,'height':300},device_scale_factor=1)
  p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:print('ERROR',e,flush=True))
  p.goto(origin+'rail_rig_probe.html',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=60000)
  Path(sys.argv[1]).write_text(json.dumps(p.evaluate('window.result'),indent=2));b.close()
finally:srv.shutdown();srv.server_close()
