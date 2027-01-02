from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import os,base64,json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent;out=Path(__file__).parent/'proof';out.mkdir(exist_ok=True)
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)));Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/cloth_preview.html'
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/tmp/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'],headless=True)
  rows=[]
  for seed in [3,8]:
   page=browser.new_page(viewport={'width':360,'height':640});page.on('pageerror',lambda e:print('ERROR',e,flush=True));page.goto(url+'?seed='+str(seed),wait_until='domcontentloaded');page.wait_for_function('window.ready===true',timeout=60_000)
   for frame in (12,45,78,114,150):
    res=page.evaluate('n=>window.frame(n)',frame);(out/f'seed{seed}_{frame}.jpg').write_bytes(base64.b64decode(res.pop('jpeg')));rows.append({'seed':seed,'frame':frame,**res});print(rows[-1],flush=True)
   page.close()
  browser.close()
 (out/'manifest.json').write_text(json.dumps(rows,indent=2))
finally:srv.shutdown();srv.server_close()
