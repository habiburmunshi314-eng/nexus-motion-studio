"""Local sampled render of a script-derived stationary route; no production changes."""
import base64,json,os,sys
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from PIL import Image
from playwright.sync_api import sync_playwright
from scene_route import validate_plan_routes,route_world_key
from shard_contract import segments,plan_id
ROOT=Path(__file__).resolve().parent
def prove(plan,out):
    if validate_plan_routes(plan,'mixed')!=['stationary']*3:raise ValueError('One stationary proof group required')
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    track=plan[0]['stationary_track'];a,b,c=(x['frame'] for x in track);total=sum(q['frames'] for q in plan)
    samples=sorted({0,a+15,a+32,b+20,c+5,c+15,c+23,total-1})
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start()
    origin=f'http://127.0.0.1:{server.server_address[1]}/';rows=[];errors=[]
    try:
        with sync_playwright() as w:
            kw=dict(headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
            if os.getenv('CHROMIUM_PATH'):kw['executable_path']=os.environ['CHROMIUM_PATH']
            browser=w.chromium.launch(**kw);page=browser.new_page(viewport={'width':540,'height':960},device_scale_factor=1)
            page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort())
            page.on('pageerror',lambda e:(errors.append(str(e)),print('PAGE ERROR',e,flush=True)))
            page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
            page.goto(origin+'stationary_route.html',wait_until='domcontentloaded');page.wait_for_function('window.ready===true',timeout=180000)
            for n in samples:
                seg=next(segments(plan,n,n+1,route_world_key));q=seg['q']
                meta=page.evaluate('q=>window.setup(q)',q)
                if meta.get('stationaryBackdropTrees',0)<32 or meta.get('stationaryBackdropGrass',0)<8000 or meta.get('backdropGroundSamples',0)<16 or meta.get('backdropGroundError',1)>.08:raise ValueError('Detailed background evidence missing')
                result=page.evaluate('([q,i,offset])=>window.drawFrame(q,i,offset)',[q,seg['start'],seg['offset']])
                result['visibility']=page.evaluate('window.measureCameraVisibility()')
                (out/f'{n}.jpg').write_bytes(base64.b64decode(result.pop('jpeg')))
                if errors or result['actor']!=q['actor_profile']['id'] or result['modelSha256']!=meta['modelSha256'] or result['stationary']['frame']!=n or result['visibility']['ratio']<.9:raise ValueError('Actual script render failed')
                rows.append(result);print('FRAME',n,result['stationary']['phase'],result['stationary']['crouch'],result['visibility']['ratio'],flush=True)
            browser.close()
    finally:server.shutdown();server.server_close()
    if max(r['stationary']['crouch'] for r in rows)<.8 or not any(r['stationary']['airborne'] for r in rows) or rows[-1]['stationary']['phase']!='GROUNDED' or rows[-1]['stationary']['crouch']>.05 or len({r['modelSha256'] for r in rows})!=1:raise ValueError('Missing actual action or continuity')
    sheet=Image.new('RGB',(1080,960))
    for j,n in enumerate(samples):sheet.paste(Image.open(out/f'{n}.jpg').resize((270,480)),(j%4*270,j//4*480))
    sheet.save(out/'contact.jpg',quality=95)
    (out/'manifest.json').write_text(json.dumps({'plan_id':plan_id(plan),'samples':rows,'errors':errors,'frames_evaluated':total,'world_metadata':meta},indent=2))
if __name__=='__main__':prove(json.loads(Path(sys.argv[1]).read_text()),sys.argv[2])
