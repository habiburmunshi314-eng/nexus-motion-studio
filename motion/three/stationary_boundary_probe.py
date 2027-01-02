"""Short real render boundary diagnostic: distinguish physical rig delta from
quaternion sign or renderer matrix roundoff. Never relax a failed join blindly."""
import base64,json,os,sys,time,math
from pathlib import Path
from threading import Thread
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from shard_contract import segments
from scene_route import route_world_key
ROOT=Path(__file__).resolve().parent
plan=json.loads(Path(sys.argv[1]).read_text());out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}/';results={};errors=[]
try:
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
  for name,frames in [('rendered',[0,35,127,145,160,170,173,174,175,204]),('replayed',[174,175,176,204])]:
   page=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1)
   page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort())
   page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(origin+'stationary_route.html',wait_until='domcontentloaded');page.wait_for_function('window.ready===true',timeout=180000)
   rows=[]
   for n in frames:
    s=next(segments(plan,n,n+1,route_world_key));q=s['q'];meta=page.evaluate('q=>window.setup(q)',q)
    pre=page.evaluate('n=>window.previousPose(n)',n) if n==174 else None
    r=page.evaluate('([q,i,o])=>window.drawFrame(q,i,o)',[q,s['start'],s['offset']]);(out/f'{name}_{n}.jpg').write_bytes(base64.b64decode(r.pop('jpeg')))
    if n in (0,35,127,145,160,174,176,204):r['visibility']=page.evaluate('window.measureCameraVisibility()')
    rows.append({'n':n,'pre':pre,**r})
    print(name,n,'phase',r['stationary']['phase'],'soles',r['stationary']['sole'],'fixes',r['stationary']['fixes'],flush=True)
   results[name]=rows;page.close()
  b.close()
finally:server.shutdown();server.server_close()
(out/'manifest.json').write_text(json.dumps({'results':results,'errors':errors},indent=2))
assert not errors,errors
a=next(r for r in results['rendered'] if r['n']==174);b=next(r for r in results['replayed'] if r['n']==174)
for label,x,y in [('rendered pre/post',a['pre'],a['pose']),('replayed pre/post',b['pre'],b['pose']),('cross replay',a['pose'],b['pre'])]:
 dif=[(i,u,v) for i,(u,v) in enumerate(zip(x,y)) if u!=v];print(label,'diffcount',len(dif),'max',max((abs(u-v) for _,u,v in dif),default=0),'diffs',dif[:50],flush=True)

if plan[0]['stationary_version']=='backdrop-v2':
 assert a['pose']==b['pre']==b['pose'], 'Replay continuity still differs'
 assert all(r.get('visibility',{'ratio':1})['ratio']>=.9 for rs in results.values() for r in rs)
 assert all(rs[-1]['stationary']['phase']=='GROUNDED' for rs in results.values())
 print('EXACT RIG SEAM AND REPRESENTATIVE POSES PASS',flush=True)
