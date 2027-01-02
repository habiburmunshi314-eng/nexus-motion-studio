"""Actual source running gait on exact rendered forest with immutable lead."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from PIL import Image
import base64,json,time,os,math
mixed=os.getenv('NEXUS_MIXED_GAIT')=='true'
ROOT=Path(__file__).resolve().parent;out=ROOT.parent/('output/mixed_gait_lab' if mixed else 'output/run_lab');out.mkdir(parents=True,exist_ok=True);server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
frames=[];errors=[];rows=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort());p.on('pageerror',lambda e:(errors.append(str(e)),print('PAGE ERROR',e,flush=True)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  p.goto(origin+'grounded_run_proof.html'+('?mixed=1' if mixed else ''),wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=240000)
  for n,v in ([(0,0),(30,0),(45,1),(90,1),(120,2),(135,2),(165,1),(209,1)] if mixed else [(0,0),(15,0),(30,1),(45,1),(60,2),(90,2),(120,1)]):
   t=time.monotonic();r=p.evaluate('([n,v])=>window.frame(n,v)',[n,v]);(out/f'{n}.jpg').write_bytes(base64.b64decode(r.pop('jpeg')));r['seconds']=time.monotonic()-t;frames.append(r);print('FRAME',r,flush=True)
  rows=p.evaluate('window.metrics()');b.close()
finally:server.shutdown();server.server_close()
(out/'manifest.json').write_text(json.dumps(dict(frames=frames,rows=rows,errors=errors),indent=2))
assert not errors and len(rows)==(210 if mixed else 121) and len({r['modelSha256'] for r in rows})==1
assert max(r['speed'] for r in rows)>3.0 and rows[-1]['contactCount']>=5
assert rows[0]['position']['z']-rows[-1]['position']['z']>8
if mixed:
 assert max(r['speed'] for r in rows[:45])<1.5
 assert max(r['speed'] for r in rows[45:135])>3.0
 assert rows[-1]['speed']<1.5
 assert [rows[i]['gait'] for i in [0,44,45,134,135,209]]==['walk','walk','run','run','walk','walk']
 assert all(abs(r['trailOffset'])<.65 for r in rows)
assert all(abs(s['minGap'])<.035 for r in rows for s in r['sole'].values() if s['phase']=='PLANTED')
assert min(s['minGap'] for r in rows for s in r['sole'].values())>=-.014
assert any(all(s['phase']!='PLANTED' and s['minGap']>.015 for s in r['sole'].values()) for r in rows[15:])
sheet=Image.new('RGB',(1080,960))
for j,r in enumerate(frames):sheet.paste(Image.open(out/f"{r['frame']}.jpg").resize((270,480)),(j%4*270,j//4*480))
sheet.save(out/'contact.jpg',quality=95)
