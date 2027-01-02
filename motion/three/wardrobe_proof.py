"""Render genuine five-script clothed character gait proofs, not a final story."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import base64,hashlib,json,sys,subprocess,time,os
from PIL import Image
from playwright.sync_api import sync_playwright
import sys
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT.parent))
from scene_identity import _profile
from human_profiles import apply_face_variation
from wardrobe_profiles import candidate
from prepare_humans import GEN, checkout
SCRIPTS=['Aadmi jungle mein chalta hai','Ladki pahad mein paidal chalti hai','Aadmi raaste par khada hai','Mahila bazaar mein paidal chalti hai','Aadmi office mein jaata hai']
VARIANTS=['jacket','jacket','striped','denim','denim']
def run():
    out=ROOT.parent/'output'/'wardrobe_lab';out.mkdir(parents=True,exist_ok=True)
    profiles=[_profile(s) for s in SCRIPTS]
    pd=GEN/'profile_tests';pd.mkdir(exist_ok=True)
    for p,variant in zip(profiles,VARIANTS):
        config=pd/(p['id']+'.json');params=candidate(p,variant)
        catalog_path=GEN/'public/assets/catalog.json'
        if catalog_path.is_file():params=apply_face_variation(params,json.loads(catalog_path.read_text()))
        if '--reuse-exported' in sys.argv:
            if not config.is_file() or json.loads(config.read_text())!=params:raise ValueError('Reused profile parameters mismatch')
        else:
            config.write_text(json.dumps(params,indent=2))
            subprocess.run(['node','--import','tsx','scripts/export-cli.ts','--params',str(config),'--formats','glb','--detail',params['detail'],'--out',str(pd)],cwd=GEN,check=True)
        p['wardrobe_variant']=variant
        p['model_sha256']=hashlib.sha256((pd/(p['id']+'.glb')).read_bytes()).hexdigest()
    assert len({p['model_sha256'] for p in profiles})==5
    handler=partial(SimpleHTTPRequestHandler,directory=str(ROOT))
    server=ThreadingHTTPServer(('127.0.0.1',0),handler);Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_address[1]}/'
    reports=[];errors=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
            page=browser.new_page(viewport={'width':540,'height':960},device_scale_factor=1);page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'data:','blob:')) else r.abort())
            page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
            page.goto(origin+'human_proof.html',wait_until='domcontentloaded');page.wait_for_function('window.ready===true',timeout=120000)
            for p in profiles:
                entry={'profile':p,'frames':[]}
                try:
                    entry['metadata']=page.evaluate('p=>window.loadProfile(p)',p)
                    for i,view in [(0,0),(30,0),(60,1),(90,2)]:
                        started=time.monotonic()
                        res=page.evaluate('([i,v])=>window.frame(i,v)',[i,view])
                        (out/f"{p['id']}_{i:03d}.jpg").write_bytes(base64.b64decode(res.pop('frameData').split(',')[1]));res['render_seconds']=time.monotonic()-started;entry['frames'].append(res)
                    planted=[sole['minGap'] for frame in entry['frames'] for sole in frame.get('sole',{}).values() if sole['phase']=='PLANTED']
                    entry['planted_sole_min_gap_m']=min(planted) if planted else None
                    entry['planted_sole_max_gap_m']=max(planted) if planted else None
                    entry['status']='motion_proof_pending_visual_qa' if entry['frames'][-1]['contactCount']>=2 and entry['frames'][-1]['position'][2]>1 and len(planted)>=3 and max(map(abs,planted))<.02 else 'insufficient_grounded_motion'
                except Exception as ex:entry['status']='failed';entry['error']=str(ex)[:1000]
                reports.append(entry);print(json.dumps(entry,ensure_ascii=False)[:1300],flush=True)
            browser.close()
    finally:server.shutdown();server.server_close()
    (out/'human_manifest.json').write_text(json.dumps({'status':'lab_candidate_visual_qa_required','reports':reports,'browser_errors':errors},indent=2))
    sheet=Image.new('RGB',(270*5,480*4))
    for j,p in enumerate(profiles):
        for i,frame in enumerate((0,30,60,90)):
            f=out/f"{p['id']}_{frame:03d}.jpg"
            if f.exists():sheet.paste(Image.open(f).resize((270,480)),(270*j,480*i))
    sheet.save(out/'contact.jpg',quality=92)
    if errors or any(e['status']!='motion_proof_pending_visual_qa' for e in reports):raise SystemExit('Character gait proof did not pass all checks')
if __name__=='__main__':run()
