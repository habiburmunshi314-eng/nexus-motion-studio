"""Local-only silent Night Street native render bridge. No public server."""
from pathlib import Path
from contextlib import contextmanager
import subprocess,socket,os,time,urllib.request,signal,base64
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'vendor/night-street'
@contextmanager
def city_server(out):
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    origin=f'http://127.0.0.1:{port}/'
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    # Dev-only source debug frame clock; hide framework overlay and disable telemetry.
    config=SRC/'next.config.ts';text=config.read_text()
    if 'devIndicators: false' not in text:
        old='const nextConfig: NextConfig = {'
        if text.count(old)!=1:raise ValueError('Unexpected city framework config')
        config.write_text(text.replace(old,old+'\n  devIndicators: false,'))
    with (out/'city_server.log').open('w') as log:
        proc=subprocess.Popen([str(SRC/'node_modules/.bin/next'),'dev','--hostname','127.0.0.1','--port',str(port)],cwd=SRC,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,env={**os.environ,'NEXT_TELEMETRY_DISABLED':'1'})
        try:
            for i in range(150):
                if proc.poll() is not None:raise RuntimeError('Local city server stopped')
                try:
                    with urllib.request.urlopen(origin,timeout=5) as r:
                        if r.status==200:break
                except OSError:pass
                time.sleep(.5)
            else:raise RuntimeError('City source server did not start')
            yield origin
        finally:
            try:os.killpg(proc.pid,signal.SIGTERM)
            except ProcessLookupError:pass
            proc.wait(timeout=15)
def setup_city(page,origin,seed):
    if not isinstance(seed,int) or not 0<=seed<=0xffffffff:raise ValueError('Invalid city seed')
    page.goto(origin+'?seed='+str(seed),wait_until='domcontentloaded',timeout=120000)
    page.wait_for_function('window.__scene && document.querySelector("canvas")',timeout=360000)
    source=(ROOT/'city_film.mjs').read_text().replace('export function createCityFilm','function createCityFilm')
    page.evaluate('''([source,seed])=>{(0,eval)(source+'\\nwindow.nexusCreateCityFilm=createCityFilm;'); const s=window.__scene;
       s.walker.phase=0;s.walker.speed=0;s.walker.roll=0;s.walker.contact=null;
       const start=.35+(seed%173)/3000;
       window.nexusCity=window.nexusCreateCityFilm({scene:s,seed,start,fps:30,yaw:0,pitch:-.02});
    }''',[source,seed])
    return {'actor':None,'world':'quiet-city:'+str(seed),'citySeed':seed}
def city_frame(page,frame):
    r=page.evaluate('''frame=>{const r=window.nexusCity.frame(frame);
    return {...r,frame,actor:null,pos:{x:r.position[0],y:r.position[1],z:r.position[2]},renderInfo:window.__scene.info(),jpeg:window.__scene.renderer.domElement.toDataURL("image/jpeg",.95).split(",")[1]};}''',frame)
    if abs(r['clock']-(frame+1)/30)>1e-7 or r['contact'] is not None or r['renderInfo']['triangles']<=1000:raise ValueError('City fixed clock or clearance failed: '+str(r))
    return r,base64.b64decode(r.pop('jpeg'))
