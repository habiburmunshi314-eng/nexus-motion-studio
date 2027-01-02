from pathlib import Path
import argparse,json,threading,http.server,urllib.parse
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
for n in ('browser','three','repo','mountain','shared'):p.add_argument('--'+n,required=True,type=Path)
a=p.parse_args()
for n in ('browser','three','repo','mountain','shared'):setattr(a,n,getattr(a,n).resolve())
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def translate_path(self,url):
  path=urllib.parse.unquote(urllib.parse.urlsplit(url).path)
  roots={'/nexus_motion_quality/':a.repo,'/nexus_research/forest_microhabitat/motion/three/vendor/node_modules/three/':a.three,'/nexus_research/mountain_panorama_environment/motion/three/':a.mountain,'/nexus_research/native_walk_mountain/':here}
  for prefix,root in roots.items():
   if path.startswith(prefix):
    q=(root/path[len(prefix):]).resolve()
    if q==root or root in q.parents:return str(q)
    suffix=path[len(prefix):]
    allow={'landscape.mjs','road_extension.mjs','script_world_triangle_sampler.mjs','script_world_macro_guard.mjs'}
    if root==a.mountain and suffix in allow and q==(a.shared/suffix).resolve() and a.shared in q.parents:return str(q)
  return str(here/'not-found')
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as x:
 browser=x.chromium.launch(executable_path=str(a.browser),args=['--no-sandbox','--disable-dev-shm-usage'])
 page=browser.new_page(viewport={'width':1080,'height':1920})
 page.on('response',lambda r:print('HTTP',r.status,r.url,flush=True)if r.status>=400 else None)
 page.on('console',lambda m:print(m.type,m.text,flush=True))
 page.goto(f'http://127.0.0.1:{server.server_port}/nexus_research/native_walk_mountain/camera_index.html')
 page.wait_for_function('()=>window.scenicReceipt||window.failure',timeout=240000)
 result=page.evaluate('()=>window.scenicReceipt||{status:"HOLD",error:window.failure}')
 (here/'scenic_receipt.json').write_text(json.dumps(result,indent=2))
 print(json.dumps({k:v for k,v in result.items()if k not in ('samples','actualBoxes','candidates','originalCaptionClock')},indent=2),flush=True)
 browser.close()
server.shutdown()
