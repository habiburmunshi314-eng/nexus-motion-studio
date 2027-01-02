from pathlib import Path
from functools import partial
from threading import Thread
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
import sys,json,base64,os
root=Path(__file__).parent.resolve();out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)));Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}'
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/tmp/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  rows=[]
  for seed in ([int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else [718201,1249197]):
   p=b.new_page(viewport={'width':360,'height':640});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
   p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
   p.goto(base+f'/schwarzschild_scene.html?seed={seed}',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=60000)
   for n,style in [(0,'push'),(45,'arc'),(90,'push'),(135,'pull'),(179,'arc')]:
    a={'seed':seed,'frame':n,'rays':p.evaluate('([n,s])=>window.probeFrame(n,s)',[n,style])};rows.append(a);(out/'manifest.json').write_text(json.dumps(rows,indent=2));print(seed,n,[(x['gpu']['status'],x['cpu']['status'],round(x['gpu']['firstHit'],2)) for x in a['rays']],flush=True)
    if errors:raise RuntimeError(errors)
   p.close()
  b.close()
finally:srv.shutdown();srv.server_close()
