"""Actual production scene camera-path sampled across full 236-frame gait track.
Supply the immutable previously verified plan and cast manifest/models.
No music, generation of new actor, or default-route substitution."""
from pathlib import Path
import base64,json,os,time,sys,hashlib
from functools import partial
from threading import Thread
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT=Path(__file__).resolve().parent
q=json.loads(Path(os.environ['NEXUS_PROOF_PLAN']).read_text())
assert sum(x['frames'] for x in q)==236 and len({x['actor_profile']['id'] for x in q})==1
mode=os.getenv('NEXUS_PROOF_TEVY')=='true'
if mode:
 for x in q:x['tevy_forest']=True
out=ROOT.parent/'output'/('gait_camera_tevy_visibility' if mode else 'gait_camera_visibility');out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
rows=[];errors=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:(errors.append(str(e)),print('PAGE ERROR',e,flush=True)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  p.goto(origin+'grounded_cast.html',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=240000)
  meta=p.evaluate('q=>window.setup(q)',q[0]);print('META',meta,flush=True)
  for n in [10,95,161,205,230,235]:
   shot=next(x for x in q if x['start']<=n<x['start']+x['frames']);t=time.monotonic()
   r=p.evaluate('([q,i,offset])=>window.drawFrame(q,i,offset)',[shot,n-shot['start'],shot['start']])
   (out/f'{n}.jpg').write_bytes(base64.b64decode(r.pop('jpeg')));r['visibility']=p.evaluate('window.measureCameraVisibility()');r.update(frame=n,seconds=time.monotonic()-t);rows.append(r);print('FRAME',r,flush=True)
  b.close()
finally:server.shutdown();server.server_close()
(out/'manifest.json').write_text(json.dumps(dict(meta=meta,frames=rows,errors=errors),indent=2))
assert not errors and len(rows)==6 and len({r['modelSha256'] for r in rows})==1
assert rows[-1]['modelSha256']==meta['modelSha256'] and rows[-1]['speed']<1.5
assert all(r['visibility']['ratio']>.90 for r in rows),[r['visibility'] for r in rows]
assert max(r['speed'] for r in rows)>3
assert min(s['minGap'] for r in rows for s in r['sole'].values())>=-.014
sheet=Image.new('RGB',(810,960))
for i,r in enumerate(rows):sheet.paste(Image.open(out/f"{r['frame']}.jpg").resize((270,480)),((i%3)*270,(i//3)*480))
sheet.save(out/'contact.jpg',quality=94)
