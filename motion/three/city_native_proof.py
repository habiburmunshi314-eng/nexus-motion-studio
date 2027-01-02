"""Two actual native 1080x1920 silent city seed proofs, not a production story."""
from pathlib import Path
from city_session import city_server, setup_city, city_frame, ROOT
from playwright.sync_api import sync_playwright
from PIL import Image
import os,io,json,time,numpy as np
out=ROOT.parent/'output/city_native_lab';out.mkdir(parents=True,exist_ok=True)
rows=[];errors=[]
with city_server(out) as origin:
 with sync_playwright() as w:
  browser=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=browser.new_page(viewport={'width':1080,'height':1920},device_scale_factor=1)
  p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort())
  p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  for seed in (123,827):
   setup_city(p,origin,seed);first=None;prior=None
   for i in (0,1,2,3):
    st=time.monotonic();r,data=city_frame(p,i)
    im=Image.open(io.BytesIO(data)).convert('RGB')
    if im.size!=(1080,1920) or np.asarray(im.resize((32,32))).std()<6:raise ValueError('Non-native or blank city frame')
    small=np.asarray(im.resize((180,320)),dtype=np.int16)
    r['motionFraction']=float(np.mean(np.max(np.abs(small-prior),axis=2)>6)) if prior is not None else None
    prior=small;r['seed']=seed;r['seconds']=time.monotonic()-st
    im.save(out/f'{seed}_{i}.jpg',quality=94);rows.append(r);print(json.dumps(r),flush=True)
  browser.close()
(out/'manifest.json').write_text(json.dumps({'rows':rows,'errors':errors},indent=2))
assert not errors and len(rows)==8
for seed in (123,827):
 a,b=[r for r in rows if r['seed']==seed][::3]
 assert np.linalg.norm(np.array(a['position'])-np.array(b['position']))>.001
sheet=Image.new('RGB',(1080,960))
for j,r in enumerate(rows):
 sheet.paste(Image.open(out/f"{r['seed']}_{r['frame']}.jpg").resize((270,480)),((j%4)*270,(j//4)*480))
sheet.save(out/'contact.jpg',quality=93)
