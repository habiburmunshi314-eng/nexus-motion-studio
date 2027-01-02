"""Actual source running gait on exact rendered forest with immutable lead."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from PIL import Image
import base64,json,time,os,math
male=os.getenv('NEXUS_ACTION_MALE')=='true'
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/('output/stationary_actions_male_lab' if male else 'output/stationary_actions_lab');out.mkdir(parents=True,exist_ok=True);server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
frames=[];errors=[];rows=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:(errors.append(str(e)),print('PAGE ERROR',e,flush=True)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  p.goto(origin+'grounded_stationary_actions.html'+('?actor=5e1bae15fc79e3e9&seed=3074300917' if male else ''),wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=240000)
  for n,v in ([(0,0),(35,1),(52,1),(80,0),(94,1),(103,1),(113,1),(140,0)]):
   t=time.monotonic();r=p.evaluate('([n,v])=>window.frame(n,v)',[n,v]);(out/f'{n}.jpg').write_bytes(base64.b64decode(r.pop('jpeg')));r['seconds']=time.monotonic()-t;frames.append(r);print('FRAME',r,flush=True)
  rows=p.evaluate('window.metrics()');b.close()
finally:server.shutdown();server.server_close()
(out/'manifest.json').write_text(json.dumps(dict(frames=frames,rows=rows,errors=errors),indent=2))
assert not errors and len(rows)==141
assert max(r['crouch'] for r in rows)>=.8 and rows[0]['hip'][1]-min(r['hip'][1] for r in rows[20:58])>.20
assert any(r['accepted'] for r in rows) and sum(r['airborne'] for r in rows)>=10 and rows[-1]['phase']=='GROUNDED'
assert max(r['position'][1] for r in rows)-rows[0]['position'][1]>.20
assert min(v['minGap'] for r in rows for v in r['sole'].values())>=-.014
assert max(abs(v['minGap']) for r in rows for v in r['sole'].values() if v['phase']=='PLANTED')<.03
assert all(r['visibility']['ratio']>.9 for r in frames) and len({r['sha'] for r in frames})==1
sheet=Image.new('RGB',(1080,960))
for j,r in enumerate(frames):sheet.paste(Image.open(out/f"{r['frame']}.jpg").resize((270,480)),(j%4*270,j//4*480))
sheet.save(out/'contact.jpg',quality=95)
