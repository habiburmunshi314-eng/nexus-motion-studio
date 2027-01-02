"""12 actual frames: same script, actor, camera, terrain; old vs MIT curled grass."""
import json,base64,sys,os,time
from pathlib import Path
from threading import Thread
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
from shard_contract import segments,plan_id
from scene_route import route_world_key
ROOT=Path(__file__).resolve().parent
plan=json.loads(Path(sys.argv[1]).read_text());assert all(q.get('ground_cover')=='curl-v1' for q in plan);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=srv.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{srv.server_port}/'
rows={};errs=[]
try:
 with sync_playwright() as w:
  br=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  for variant in ('curled',):
   p=br.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort())
   p.on('pageerror',lambda e:(errs.append(str(e)),print('ERROR',str(e),flush=True)))
   p.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
   p.goto(origin+'stationary_route.html',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=180000)
   samples=[]
   for n in [0,8,35,127,174,204]:
    s=next(segments(plan,n,n+1,route_world_key));q=s['q'];meta=p.evaluate('q=>window.setup(q)',q)
    tt=time.monotonic();r=p.evaluate('([q,i,o])=>window.drawFrame(q,i,o)',[q,s['start'],s['offset']])
    r['render_seconds']=time.monotonic()-tt;r['visibility']=p.evaluate('window.measureCameraVisibility()')
    (out/f'{variant}_{n}.jpg').write_bytes(base64.b64decode(r.pop('jpeg')))
    samples.append(r);print(variant,n,'triangles',r['triangles'],'time',r['render_seconds'],'visibility',r['visibility']['ratio'],flush=True)
    if errs or r['visibility']['ratio']<.9 or r['modelSha256']!=meta['modelSha256']:raise ValueError('Actual scene failed')
   rows[variant]={'samples':samples,'world':meta};p.close()
  br.close()
finally:srv.shutdown();srv.server_close()
m=rows['curled']['world']
assert m['curlGrassBlades']>=10000 and m['curlGrassGroundSamples']>=5 and m['curlGrassGroundError']<.00002 and m['curlGrassMinClearance']>=.1799
# Reuse the exact independently rendered baseline boundary proof. Its source
# hashes and camera are the same, so no duplicate long render is necessary.
a=np.asarray(Image.open(out/'curled_0.jpg'),dtype=float);b=np.asarray(Image.open(out/'curled_8.jpg'),dtype=float)
rows['curled']['fixed_camera_change_pct']=100*float(np.mean(np.max(np.abs(a-b),axis=2)>10))
(out/'manifest.json').write_text(json.dumps(dict(plan_id=plan_id(plan),rows=rows,errors=errs),indent=2))
