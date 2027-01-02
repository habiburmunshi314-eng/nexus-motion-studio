"""Real combined scene/actor preview; generated profile bytes are independently audited."""
from pathlib import Path
import json,hashlib,base64,sys,os,time
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT.parent))
from planner import plan
SCRIPTS=['Aadmi jungle mein chalta hai','Ladki pahad mein paidal chalti hai']
def run():
 out=ROOT.parent/'output'/'grounded_cast_lab';out.mkdir(parents=True,exist_ok=True)
 records=json.loads((ROOT/'vendor/ara-human/profile_tests/cast_manifest.json').read_text())['actors']
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
 reports=[];errors=[]
 try:
  with sync_playwright() as pw:
   b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
   p=b.new_page(viewport={'width':540,'height':960},device_scale_factor=1);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort());p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
   p.goto(origin+'grounded_cast.html',wait_until='domcontentloaded');p.wait_for_function('window.ready===true',timeout=120000)
   for script in SCRIPTS:
    q=plan(script)[0];q['frames']=91;record=next(r for r in records if r['id']==q['actor_profile']['id'])
    assert hashlib.sha256((ROOT/'vendor/ara-human/profile_tests'/(record['id']+'.glb')).read_bytes()).hexdigest()==record['sha256']
    meta=p.evaluate('q=>window.setup(q)',q);entry={'script':script,'profile':q['actor_profile'],'setup':meta,'frames':[]}
    for frame,style in [(0,'follow'),(30,'follow'),(60,'pull'),(90,'arc')]:
     start=time.monotonic();shot={**q,'camera':style}
     res=p.evaluate('([q,i])=>window.drawFrame(q,i,0)',[shot,frame]);(out/f"{record['id']}_{frame:03d}.jpg").write_bytes(base64.b64decode(res.pop('jpeg').split(',')[-1]));res['frame']=frame;res['render_seconds']=time.monotonic()-start;entry['frames'].append(res);print(json.dumps(res),flush=True)
    reports.append(entry)
   b.close()
 finally:server.shutdown();server.server_close()
 sheet=Image.new('RGB',(4*270,2*480))
 for j,r in enumerate(reports):
  for i,frame in enumerate((0,30,60,90)):sheet.paste(Image.open(out/f"{r['profile']['id']}_{frame:03d}.jpg").resize((270,480)),(i*270,j*480))
 sheet.save(out/'contact.jpg',quality=92)
 (out/'manifest.json').write_text(json.dumps({'reports':reports,'errors':errors},indent=2))
 for r in reports:
  f=r['frames'];assert len({x['modelSha256'] for x in f})==1;assert f[-1]['contactCount']>=2;assert abs(f[-1]['pos']['z']-f[0]['pos']['z'])>1
  for x in f:
   for sole in x['sole'].values():
    if sole['phase']=='PLANTED':assert abs(sole['minGap'])<.025,sole
 assert len({r['frames'][0]['modelSha256'] for r in reports})==2 and not errors
if __name__=='__main__':run()
