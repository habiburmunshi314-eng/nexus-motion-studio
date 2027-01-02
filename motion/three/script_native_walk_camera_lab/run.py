import json,threading,http.server,os,argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--browser',required=True,type=Path,help='Isolated known Chromium executable')
parser.add_argument('--assets',required=True,type=Path,help='Directory of exact two pinned GLBs')
parser.add_argument('--three',required=True,type=Path,help='Directory of pinned Three.js 0.187 package (build/ and examples/)')
parser.add_argument('--repo',required=True,type=Path,help='NEXUS repo root with motion/three source files')
a=parser.parse_args()
for k in ('browser','assets','three','repo'):setattr(a,k,getattr(a,k).resolve())
os.chdir(here.parent.parent)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def translate_path(self,url):
        # Serve only explicit local dependency roots and this source package.
        import urllib.parse
        path=urllib.parse.unquote(urllib.parse.urlsplit(url).path)
        prefixes={'/nexus_research/native_walk_camera/assets/':a.assets,
                  '/nexus_research/forest_microhabitat/motion/three/vendor/node_modules/three/':a.three,
                  '/nexus_motion_quality/':a.repo,
                  '/nexus_research/native_walk_camera/':here,
                  '/nexus_research/native_walk_terrain/receipt.json':here/'baseline_hold_receipt.json.txt'}
        for prefix,root in prefixes.items():
            if path.startswith(prefix):
                q=(root/path[len(prefix):]).resolve()
                if q==root or root in q.parents:return str(q)
        return str(here/'not-found')
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Quiet)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=str(a.browser),args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page=b.new_page(viewport={'width':1080,'height':1920})
    page.on('console',lambda m:print(m.type,m.text,flush=True))
    page.on('pageerror',lambda e:print('pageerror',e,flush=True))
    page.goto(f'http://127.0.0.1:{server.server_port}/nexus_research/native_walk_camera/index.html')
    page.wait_for_function('()=>window.failure||window.ready',timeout=150000)
    out=page.evaluate('()=>window.receipt||{status:"HOLD",error:window.failure,rasterCount:0}')
    (here/'receipt.json').write_text(json.dumps(out,indent=2))
    cam=page.evaluate('()=>window.cameraReceipt||null')
    if cam:
        (here/'camera_receipt.json').write_text(json.dumps(cam,indent=2))
        print(json.dumps({k:v for k,v in cam.items() if k!='rows'},indent=2),flush=True)
    if out.get('failures')==[] and cam and not cam['failedTicks'] and cam['status']=='actual_refined_camera_pass':
        frames=here/'frames';frames.mkdir(exist_ok=True);reps=[]
        for tick in [0,12,24,36,48,59,60,72,96,119]:
            r=page.evaluate('(t)=>window.renderDiagnostic(t)',tick);f=frames/f'tick-{tick:03d}.png';f.write_bytes(__import__('base64').b64decode(page.evaluate('()=>document.querySelector("canvas").toDataURL("image/png").split(",")[1]')));r['sha256']=__import__('hashlib').sha256(f.read_bytes()).hexdigest();reps.append(r)
        (here/'raster_receipt.json').write_text(json.dumps({'status':'diagnostic_native_frames_not_quality_grade','frames':reps,'rasterCount':len(reps)},indent=2))
    print(json.dumps({k:v for k,v in out.items() if k not in ('rows','curveProposal')},indent=2),flush=True)
    b.close()
server.shutdown()
