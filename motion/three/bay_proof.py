"""Actual silent pinned Bay source proof, no gameplay/audio or external requests."""
from pathlib import Path
import base64,json,math,os,time,socket,subprocess,urllib.request
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/'output'/'bay_lab';out.mkdir(parents=True,exist_ok=True)
src=ROOT/'vendor'/'bay-ride'
with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
origin=f'http://127.0.0.1:{port}/'
log=(out/'server.log').open('w')
proc=subprocess.Popen(['pnpm','exec','vite','--host','127.0.0.1','--port',str(port),'--strictPort'],cwd=src,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
rows=[];errors=[]
try:
 for i in range(90):
  if proc.poll() is not None:raise RuntimeError('Vite source server stopped')
  try:
   if urllib.request.urlopen(origin,timeout=1).status==200:break
  except OSError:pass
  time.sleep(.5)
 else:raise RuntimeError('Vite server did not start')
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1)
  p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort())
  p.on('pageerror',lambda e:(errors.append(str(e)),print('ERROR',e,flush=True)))
  p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  base='&skipintro=1&nohud&nostar&t=8&tod=golden&kuwahara=0&mobile=0&msaa=0&tier=dpr:1,res:0.8/0.8/0.8,singlePass:1,shadow:512,charShadow:256,flora:xlow,seaMesh:2,refl:0.2/2/0,treeCards:0.35,treeMass:0,seaLite:1,bloom:0.2,shadowEvery:1'
  p.goto(origin+'?boat=1&cam=flank'+base,wait_until='domcontentloaded');p.wait_for_function('window.__ready===true && typeof window.__nexusBayFrame==="function"',timeout=360000)
  p.evaluate('window.__nexusHideRider=true')
  for i,v,preset in [(240,'flank','golden'),(255,'flank','golden'),(270,'flank','golden'),(285,'front','golden'),(300,'front','golden'),(315,'chase','sunset')]:
   start=time.monotonic();r=p.evaluate('([i,v,p])=>window.__nexusBayFrame(i,v,p)',[i,v,preset]);(out/f'{i:03d}.jpg').write_bytes(base64.b64decode(r.pop('image')));r.update({'frame':i,'view':v,'seconds':time.monotonic()-start});rows.append(r);print('RENDER',r,flush=True)
  b.close()
finally:
 import signal
 try:os.killpg(proc.pid,signal.SIGTERM)
 except ProcessLookupError:pass
 proc.wait();log.close()
(out/'manifest.json').write_text(json.dumps({'samples':rows,'errors':errors},indent=2))
assert len(rows)==6 and not errors and all(r['audio']=='disabled' and r['boat']['mode']=='scripted' for r in rows)
a,b=rows[0]['boat'],rows[-1]['boat'];assert math.hypot(a['x']-b['x'],a['z']-b['z'])>15
assert max(r['water'] for r in rows)-min(r['water'] for r in rows)>.1
assert max(r['boat']['pitch'] for r in rows)-min(r['boat']['pitch'] for r in rows)>.01
sheet=Image.new('RGB',(810,960))
for j,i in enumerate([240,255,270,285,300,315]):sheet.paste(Image.open(out/f'{i:03d}.jpg').resize((270,480)),(j%3*270,j//3*480))
sheet.save(out/'contact.jpg',quality=94)
