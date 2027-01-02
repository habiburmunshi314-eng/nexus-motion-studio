"""Actual fixed-camera motion test for MIT fictional lagoon. No source audio."""
from pathlib import Path
import os,base64,json,time,subprocess,socket,urllib.request,signal,math
import numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image
from prepare_water_world import SRC
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/'output'/'water_world_lab';out.mkdir(parents=True,exist_ok=True)
with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
origin=f'http://127.0.0.1:{port}/';rows=[];errors=[]
with (out/'server.log').open('w') as log:
 proc=subprocess.Popen([str(SRC/'node_modules/.bin/vite'),'--host','127.0.0.1','--port',str(port),'--strictPort'],cwd=SRC,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 try:
  for _ in range(60):
   if proc.poll() is not None:raise RuntimeError('Local Vite exited')
   try:
    with urllib.request.urlopen(origin+'water_world_scene.html',timeout=1) as r:
     if r.status==200:break
   except OSError:time.sleep(.5)
  else:raise RuntimeError('Local Vite not ready')
  with sync_playwright() as w:
   b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
   p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1)
   p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort())
   p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
   p.goto(origin+'water_world_scene.html',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=240000)
   for n,v in [(0,0),(30,0),(60,1),(90,1)]:
    t=time.monotonic();r=p.evaluate('([n,v])=>window.frame(n,v)',[n,v]);(out/f'{n}.jpg').write_bytes(base64.b64decode(r.pop('jpeg')));r['seconds']=time.monotonic()-t;rows.append(r);print(r,flush=True)
   b.close()
 finally:
  try:os.killpg(proc.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  proc.wait()
def pct(a,b):
 x=np.asarray(Image.open(out/f'{a}.jpg').convert('RGB')).astype('int16');y=np.asarray(Image.open(out/f'{b}.jpg').convert('RGB')).astype('int16')
 assert x.shape==y.shape==(960,540,3)
 return float(np.mean(np.max(np.abs(x-y),axis=2)>12)*100)
motion=[pct(0,30),pct(60,90)]
(out/'manifest.json').write_text(json.dumps({'rows':rows,'errors':errors,'fixed_camera_moving_pixels_pct':motion},indent=2))
assert not errors and len(rows)==4 and all(len(r['boats'])==2 and all(b['depth']>1 for b in r['boats']) for r in rows)
assert rows[0]['position']==rows[1]['position'] and rows[2]['position']==rows[3]['position']
assert min(motion)>1
assert all(math.dist(rows[0]['boats'][i]['p'],rows[-1]['boats'][i]['p'])>2 for i in range(2))
assert max(r['wave']['h'] for r in rows)-min(r['wave']['h'] for r in rows)>.01
sheet=Image.new('RGB',(1080,1920))
for j,r in enumerate(rows):sheet.paste(Image.open(out/f"{r['frame']}.jpg"),((j%2)*540,(j//2)*960))
sheet.save(out/'contact.jpg',quality=93)
