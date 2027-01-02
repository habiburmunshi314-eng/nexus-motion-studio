"""Geometry-only browser verification. No raster, renderer, screenshots, or dispatch."""
from pathlib import Path
import argparse, hashlib, json, os
from functools import partial
from threading import Thread
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--preview-dir',type=Path,required=True);ap.add_argument('--metrics',type=Path,required=True);a=ap.parse_args()
 root=a.preview_dir.resolve();dest=a.metrics.resolve();cwd=Path.cwd().resolve()
 if not root.is_dir() or not root.is_relative_to(cwd) or not dest.is_relative_to(cwd) or dest.exists() or a.metrics.is_symlink() or dest.suffix!='.json':raise ValueError('Only new isolated geometry-proof JSON permitted')
 data=json.loads((root/'native_input.json').read_text());meta=data['materials']
 if len(meta['output'])!=45 or hashlib.sha256(json.dumps(meta,sort_keys=True,separators=(',',':')).encode()).hexdigest()!='ef716530ee9534d81afc9ba92d6240698b056a7cad5797f915e581bad780c6fd':raise ValueError('Unverified source inventory')
 for name,h in meta['output'].items():
  if Path(name).name!=name or not name.endswith('.png') or hashlib.sha256((root/'maps'/name).read_bytes()).hexdigest()!=h:raise ValueError('Material byte mismatch')
 class Handler(SimpleHTTPRequestHandler):
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root)))
 Thread(target=server.serve_forever,daemon=True).start()
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.environ['CHROMIUM_PATH'],headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
   page=browser.new_page(viewport={'width':1280,'height':720},device_scale_factor=1)
   page.goto(f'http://127.0.0.1:{server.server_port}/native_preflight.html',wait_until='load',timeout=90000)
   page.wait_for_function('window.pilotReady || window.pilotError',timeout=90000)
   err=page.evaluate('window.pilotError')
   if err:raise RuntimeError(err)
   met=page.evaluate('window.proofMetrics');f=data['facade'];road=f['road_data']['pavement_mesh']
   if not met['labOptInNegative'] or met['actualWallRayChecks']!=f['metrics']['opening_sample_checks'] or met['trim']!=f['metrics']['trim_shape_count'] or met['uvChecks']!=len(road['triangles'])*3 or met['supportChecks']!=len(road['vertices_xz'])+sum(len(p['footprint']) for p in data['plan']['plots']) or len(met['best']['visible'])<3:raise ValueError('Geometry acceptance failed')
   with dest.open('x') as out:json.dump(met,out,indent=2)
   print(json.dumps(met,indent=2));browser.close()
 finally:server.shutdown()
if __name__=='__main__':main()
