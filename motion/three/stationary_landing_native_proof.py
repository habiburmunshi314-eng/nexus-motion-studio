"""Three consecutive real native-resolution landing frames, no upscaling."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import os,base64,json,subprocess
from PIL import Image
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/'output/stationary_landing_native';out.mkdir(parents=True,exist_ok=True)
s=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=s.serve_forever,daemon=True).start();o=f'http://127.0.0.1:{s.server_address[1]}/';rows=[];errors=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio']);p=b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((o,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  p.goto(o+'grounded_stationary_actions.html',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=240000)
  for n in [106,107,108]:
   r=p.evaluate('n=>window.frame(n,1)',n);(out/f'{n}.jpg').write_bytes(base64.b64decode(r.pop('jpeg')));assert Image.open(out/f'{n}.jpg').size==(1080,1920);rows.append(r);print(r,flush=True)
  b.close()
finally:s.shutdown();s.server_close()
assert not errors and len(rows)==3 and all(r['phase']=='LANDING' or r['phase']=='AIRBORNE' for r in rows)
assert all(r['visibility']['ratio']>.9 for r in rows) and min(v['minGap'] for r in rows for v in r['sole'].values())>=-.014
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-start_number','106','-i',str(out/'%d.jpg'),'-frames:v','3','-c:v','libx264','-pix_fmt','yuv420p',str(out/'Nexus_Stationary_Landing.mp4')],check=True)
subprocess.run(['ffmpeg','-v','error','-i',str(out/'Nexus_Stationary_Landing.mp4'),'-f','null','-'],check=True)
(out/'manifest.json').write_text(json.dumps({'frames':rows,'errors':errors},indent=2))
