from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import os,json
ROOT=Path(__file__).resolve().parent
s=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=s.serve_forever,daemon=True).start()
o=f'http://127.0.0.1:{s.server_address[1]}/'
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio']);p=b.new_page();p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(o) else r.abort());errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(o+'camera_visibility_proof.html');p.wait_for_function('window.ready===true',timeout=30000);print(json.dumps(p.evaluate('window.result')));assert not errors,errors;b.close()
finally:s.shutdown();s.server_close()
