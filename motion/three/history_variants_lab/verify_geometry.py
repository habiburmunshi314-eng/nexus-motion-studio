"""Geometry-only dormant history variant proof. No WebGL renderer or raster."""
from pathlib import Path
import argparse,hashlib,json,os
from functools import partial
from threading import Thread
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
MANIFEST_SHA='ffa3c08736bd5163e97e7bdce4e2418500b0f4965ea8a030a771650d3a1bad8e'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--preview-dir',type=Path,required=True);ap.add_argument('--metrics',type=Path,required=True);a=ap.parse_args()
 root=a.preview_dir.resolve();dest=a.metrics.resolve();cwd=Path.cwd().resolve()
 if not root.is_dir() or not root.is_relative_to(cwd) or not dest.is_relative_to(cwd) or dest.exists() or a.metrics.is_symlink() or dest.suffix!='.json':raise ValueError('Need isolated preview and new proof JSON')
 mf=ROOT/'dependency_manifest.json'
 if sha(mf)!=MANIFEST_SHA:raise ValueError('Changed manifest')
 m=json.loads(mf.read_text())
 for base,files in [(ROOT,m['sourceFiles']),(root,m['previewFiles'])]:
  for name,h in files.items():
   rel=Path(name);q=base/rel
   if rel.is_absolute() or '..' in rel.parts or q.is_symlink() or sha(q)!=h:raise ValueError('Source mismatch '+name)
 d=json.loads((root/'native_input.json').read_text());meta=d['materials']
 if len(meta['output'])!=45 or hashlib.sha256(json.dumps(meta,sort_keys=True,separators=(',',':')).encode()).hexdigest()!=m['mapCanonicalSha']:raise ValueError('Material manifest mismatch')
 for name,h in meta['output'].items():
  if Path(name).name!=name or not name.endswith('.png') or sha(root/'maps'/name)!=h:raise ValueError('Material bytes mismatch '+name)
 class Quiet(SimpleHTTPRequestHandler):
  def log_message(self,*_):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
 Thread(target=server.serve_forever,daemon=True).start()
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.environ['CHROMIUM_PATH'],headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
   page=browser.new_page()
   page.goto(f'http://127.0.0.1:{server.server_port}/native_preflight.html',wait_until='load',timeout=90000)
   page.wait_for_function('window.pilotReady || window.pilotError',timeout=90000)
   err=page.evaluate('window.pilotError')
   if err:raise RuntimeError(err)
   g=page.evaluate('window.proofMetrics');f=d['facade'];road=f['road_data']['pavement_mesh']
   if g['labOptInNegatives']!=3 or g['actualWallRayChecks']!=f['metrics']['opening_sample_checks'] or g['trim']!=f['metrics']['trim_shape_count'] or g['uvChecks']!=3*len(road['triangles']) or g['supportChecks']!=len(road['vertices_xz'])+sum(len(p['footprint']) for p in d['plan']['plots']) or g['structuralAreaChecks']!=sum(len(b['facades']) for b in f['buildings']) or len(g['variantCounts'])<3 or g['distant']['trees']<100 or g['distant']['rootRayChecks']!=g['distant']['trees'] or g['distant']['maxGroundError']>1e-5 or len(g['best']['visible'])<3:raise ValueError('Actual geometry acceptance failed')
   with dest.open('x') as out:json.dump(g,out,indent=2)
   print(json.dumps(g,indent=2));browser.close()
 finally:server.shutdown()
if __name__=='__main__':main()
