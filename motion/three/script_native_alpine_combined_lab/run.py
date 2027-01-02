import json,threading,http.server,os,argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--browser',required=True,type=Path,help='Isolated known Chromium executable')
parser.add_argument('--assets',required=True,type=Path,help='Directory of exact two pinned GLBs')
parser.add_argument('--three',required=True,type=Path,help='Directory of pinned Three.js 0.187 package (build/ and examples/)')
parser.add_argument('--forest-shared',type=Path,help='Exact allowlisted shared forest source dependency root')
parser.add_argument('--forest',required=False,type=Path,help='Final exact forest source directory motion/three')
parser.add_argument('--macro-source',type=Path,required=True,help='Exact committed no-trail macro source file')
parser.add_argument('--macro-assets',type=Path,help='Exact preverified macro texture directory, required only for render')
parser.add_argument('--diagnostic-render',action='store_true',help='Explicit one ten-frame representative diagnostic set, never bypasses hold')
parser.add_argument('--proc',required=True,type=Path,help='Exact pinned Proc source directory')
parser.add_argument('--repo',required=True,type=Path,help='NEXUS repo root with motion/three source files')
a=parser.parse_args()
for k in ('browser','assets','three','repo','proc','forest'):
    if getattr(a,k):setattr(a,k,getattr(a,k).resolve())
if a.macro_assets:a.macro_assets=a.macro_assets.resolve()
a.macro_source=a.macro_source.resolve()
if a.forest_shared:a.forest_shared=a.forest_shared.resolve()
os.chdir(here.parent.parent)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def translate_path(self,url):
        # Serve only explicit local dependency roots and this source package.
        import urllib.parse
        path=urllib.parse.unquote(urllib.parse.urlsplit(url).path)
        prefixes={'/nexus_research/alpine_combined_native/assets/':a.assets,
                  '/nexus_research/alpine_combined_native/macro-assets/':a.macro_assets or here/'not-found',
                  '/nexus_research/forest_microhabitat/motion/three/vendor/node_modules/three/':a.three,
                  '/nexus_research/mountain_panorama_environment/motion/three/vendor/proc-tree/':a.proc,
                  '/nexus_research/mountain_panorama_environment/motion/three/':a.forest or here/'not-found',
                  '/nexus_motion_quality/motion/three/vendor/proc-tree/':a.proc,
                  '/nexus_motion_quality/':a.repo,
                  '/nexus_research/alpine_combined_native/':here,
                  '/nexus_research/native_walk_terrain/receipt.json':here/'baseline_hold_receipt.json.txt'}
        for prefix,root in prefixes.items():
            if path.startswith(prefix):
                q=(root/path[len(prefix):]).resolve()
                if q==root or root in q.parents:return str(q)
                if root==a.forest and a.forest_shared:
                    suffix=path[len(prefix):]
                    allow={'script_world_triangle_sampler.mjs','forest_atlas_budget.mjs','view_forest_native.mjs','view_forest_plan.mjs','road_extension.mjs','landscape.mjs','script_world_macro_guard.mjs','script_native_path_lab/path_gate.mjs','view_forest_sources/poisson.mjs','view_forest_sources/random.mjs','procedural_world_terrain_lab/terrain.mjs','script_world_macro_material.mjs'}
                    if suffix in allow and q==(a.forest_shared/suffix).resolve() and a.forest_shared in q.parents:return str(q)
                    if suffix=='script_world_macro_material.mjs' and q==a.macro_source:return str(q)
        return str(here/'not-found')
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Quiet)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=str(a.browser),args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page=b.new_page(viewport={'width':1080,'height':1920})
    page.on('console',lambda m:print(m.type,m.text,flush=True))
    page.on('pageerror',lambda e:print('pageerror',e,flush=True))
    page.on('response',lambda r:print('HTTP',r.status,r.url,flush=True) if r.status>=400 else None)
    page.goto(f'http://127.0.0.1:{server.server_port}/nexus_research/alpine_combined_native/index.html')
    page.wait_for_function('()=>window.failure||window.ready',timeout=240000)
    out=page.evaluate('()=>window.receipt||{status:"HOLD",error:window.failure,rasterCount:0}')
    (here/'receipt.json').write_text(json.dumps(out,indent=2))


    tr=page.evaluate('()=>window.combinedReceipt||null')
    if tr:
        (here/'combined_receipt.json').write_text(json.dumps(tr,indent=2))
        print(json.dumps({k:v for k,v in tr.items() if k not in ('rows',)},indent=2),flush=True)
    else:
        print('HOLD:',page.evaluate('()=>window.failure||window.poseReady||null'),flush=True)
    if a.diagnostic_render and tr and tr['status']=='actual_combined_skin_geometry_pass_quality_review_required' and not tr['failures'] and not tr['environmentHolds'] and tr.get('actualCombinedFarPass'):
        assert a.macro_assets and not (here/'frames').exists(), 'Explicit macro assets required; no duplicate raster set'
        shader=page.evaluate('()=>window.prepareDiagnostic({optIn:true})')
        final=page.evaluate('()=>window.combinedReceipt');assert final['status']=='actual_combined_skin_geometry_pass_quality_review_required' and not final['environmentHolds']
        (here/'combined_post_atlas_receipt.json').write_text(json.dumps(final,indent=2))
        (here/'shader_receipt.json').write_text(json.dumps(shader,indent=2))
        frames=here/'frames';frames.mkdir();reps=[]
        for tick in [0,12,24,36,48,59,60,72,96,119]:
            r=page.evaluate('(t)=>window.renderDiagnostic(t)',tick);f=frames/f'tick-{tick:03d}.png';f.write_bytes(__import__('base64').b64decode(page.evaluate('()=>document.querySelector("canvas").toDataURL("image/png").split(",")[1]')));r['sha256']=__import__('hashlib').sha256(f.read_bytes()).hexdigest();reps.append(r)
        (here/'raster_receipt.json').write_text(json.dumps({'status':'combined_native_representatives_visual_review_required','frames':reps,'rasterCount':len(reps)},indent=2))
    b.close()
server.shutdown()
