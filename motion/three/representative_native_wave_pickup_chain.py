"""Fixed dormant M01 wave→stance→carton independent native proof runner.
Only two original-clock 1080x1920 smoke rasters, plus 182 native state ticks
and six actual deterministic seeks. Never renders a full video or selects a
live route; previous local15 images are not re-rendered by this runner.
"""
from __future__ import annotations
import argparse,base64,gzip,hashlib,io,json,math,os,sys
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import native_wave_pickup_contract as nc
VERSION='native-shared-world-wave-pickup-smoke-v1'
ROUTE='rocketbox_wave_pickup_chain';PAGE='rocketbox_wave_pickup_chain.html'
FRAMES=182;SIZE=(1080,1920);SAMPLES=(0,181);SEEKS=(181,0,125,161,85,145)
MAX_JSON=20_000_000;MAX_JPEG=8_000_000
FILES=('plan.json','plan_meta.json','sample_schedule.json','native_meta.json','native_ticks.json','native_seeks.json','normalized_tracks.json','native_samples.json')
def jbytes(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def read_file(folder,name,limit):
    p=folder/name
    if p.is_symlink() or not p.is_file() or not 0<p.stat().st_size<=limit:raise ValueError('Missing/linked/empty/oversized native proof '+name)
    return p.read_bytes()
def read(folder,name):return json.loads(read_file(folder,name,MAX_JSON))
def write(folder,name,v):
    b=jbytes(v)
    if len(b)>MAX_JSON:raise ValueError('Native proof artifact too large')
    (folder/name).write_bytes(b)
def frame_name(n):return f'frame-{n:04d}.jpg'
def expected_bundle():
    import wave_pickup_chain_candidate as c
    shots,meta=c.build_candidate();c.validate_candidate_plan(shots,meta);resolved=c.resolve_fixed_proof_route(shots,meta)
    if resolved.get('route')!=ROUTE or resolved.get('page')!=PAGE or resolved.get('fixed_proof_only') is not True or resolved.get('auto_select') is not False or resolved.get('live_route_authorized') is not False or meta.get('frames')!=FRAMES or meta.get('routes')!=[ROUTE]*3 or meta.get('proof') is not False or len(shots)!=3:raise ValueError('Unreviewed fixed native proof plan or live authorization')
    samples=[]
    for n in SAMPLES:
        hits=[(i,q) for i,q in enumerate(shots) if q['start']<=n<q['start']+q['frames']]
        if len(hits)!=1:raise ValueError('Sample not on exact original caption clock')
        i,q=hits[0];samples.append({'frame':n,'shot':i,'shotLocalFrame':n-q['start'],'stage':q['wave_pickup_chain_stage'],'file':frame_name(n)})
    return shots,meta,{'version':VERSION,'mode':'smoke','frames':list(SAMPLES),'count':len(SAMPLES),'fullFrames':FRAMES,'seekFrames':list(SEEKS),'originalClock':True,'oneWorld':True,'planId':meta['plan_id'],'sourceManifestSha256':resolved['source_manifest_sha256'],'samples':samples,'fullVideoRendered':False,'liveRouteAuthorized':False}
def check_tracks(q,m,rows,size=SIZE):
    import wave_pickup_chain_candidate as c
    tracks=nc.validate_native_ticks(q,m,rows,size)
    if jbytes(tracks['graspSpec'])!=jbytes(c.native_grasp_spec()):raise ValueError('Actual normalized grasp spec differs from exact reviewed candidate')
    return tracks
def check_seeks(seeks,rows):
    if not isinstance(seeks,list) or len(seeks)!=len(SEEKS):raise ValueError('Missing six exact native seek checks')
    for n,x in zip(SEEKS,seeks):
        if not isinstance(x,dict) or x.get('frame')!=n or jbytes(x)!=jbytes(rows[n]):raise ValueError('Actual out-of-order native seek differs from cached source state')
    return True

def image_info(data,size):
    from PIL import Image,ImageStat
    if not 0<len(data)<=MAX_JPEG:raise ValueError('Native JPEG size invalid')
    with Image.open(io.BytesIO(data)) as im:
        if im.format!='JPEG' or im.size!=size:raise ValueError('Native JPEG dimensions/format invalid')
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        if max(ImageStat.Stat(im.convert('RGB').resize((32,32))).stddev)<4:raise ValueError('Blank native proof raster')
    return sha(data)

def carton_raster_witness(data,row,size):
    """Actual raster color witness in measured projected carton rectangle.
    This is explicitly not a depth mask or object segmentation. It avoids
    claiming visibility from projection alone while preserving exact source.
    """
    from PIL import Image
    c=row['cameraProof'];pos=c['cameraPosition'];f=nc.unit(nc.sub(c['target'],pos));x=nc.unit(nc.cross(f,[0,1,0]));y=nc.cross(x,f);w,h=size;tan=math.tan(math.radians(43/2));coords=[]
    for p in nc.corners(row['carton'],row['cartonQuaternion'],nc.DIMS):
        a=nc.sub(p,pos);z=nc.dot(a,f);coords.append(((nc.dot(a,x)/(z*tan*w/h)+1)*w/2,(1-nc.dot(a,y)/(z*tan))*h/2))
    bounds=(math.floor(min(p[0] for p in coords)),math.floor(min(p[1] for p in coords)),math.ceil(max(p[0] for p in coords)),math.ceil(max(p[1] for p in coords)))
    if not 0<=bounds[0]<bounds[2]<=w or not 0<=bounds[1]<bounds[3]<=h:raise ValueError('Projected carton outside actual raster')
    with Image.open(io.BytesIO(data)) as im:
        crop=im.convert('RGB').crop(bounds);pixels=list(crop.getdata())
    red=sum(1 for r,g,b in pixels if r>=1.35*max(g,1) and r>=1.2*max(b,1) and 30<=r<=220 and g<100);ratio=red/len(pixels)
    minimum=.25 if row['frame']==0 else .035
    if ratio<minimum or red<max(8,round(8*w/432)):raise ValueError('Actual projected carton region lacks expected burgundy color witness')
    return {'method':'actual_jpeg_projected_carton_burgundy_color_witness_not_depth_mask','frame':row['frame'],'bounds':list(bounds),'redPixels':red,'totalPixels':len(pixels),'ratio':ratio,'minimumRatio':minimum,'depthMaskMeasured':False}

def audit(folder):
    shots,pm,s=expected_bundle();need_files=set(FILES+tuple(x['file'] for x in s['samples']))
    if {p.name for p in folder.iterdir()}!=need_files:raise ValueError('Unexpected/missing native smoke artifacts')
    if any(jbytes(a)!=jbytes(b) for a,b in [(read(folder,'plan.json'),shots),(read(folder,'plan_meta.json'),pm),(read(folder,'sample_schedule.json'),s)]):raise ValueError('Changed exact original plan/source/caption/sample schedule')
    m=read(folder,'native_meta.json');rows=read(folder,'native_ticks.json');seeks=read(folder,'native_seeks.json');samples=read(folder,'native_samples.json')
    for q in shots:nc.validate_native_meta(q,m)
    normalized=check_tracks(shots[0],m,rows);check_seeks(seeks,rows)
    if jbytes(read(folder,'normalized_tracks.json'))!=jbytes(normalized):raise ValueError('Portable normalized static/grasp/continuous receipt mismatch')
    if not isinstance(samples,list) or len(samples)!=len(SAMPLES):raise ValueError('Missing exact two native raster samples')
    seen=set();witness=[]
    for expected,rec in zip(s['samples'],samples):
        if not isinstance(rec,dict) or set(rec)!={'sample','row','sha256','bytes','cartonWitness'} or jbytes(rec['sample'])!=jbytes(expected):raise ValueError('Changed original native raster sample metadata')
        n=expected['frame'];nc.validate_native_sample(shots[expected['shot']],m,rec['row'],rows[n]);data=read_file(folder,expected['file'],MAX_JPEG);h=image_info(data,SIZE);v=carton_raster_witness(data,rows[n],SIZE)
        if rec['sha256']!=h or rec['bytes']!=len(data) or h in seen or jbytes(rec['cartonWitness'])!=jbytes(v):raise ValueError('Duplicate or changed native sample raster/color evidence')
        seen.add(h);witness.append(v)
    return {'status':'exact_native_wave_pickup_independent_two_raster_smoke_audited','version':VERSION,'planId':pm['plan_id'],'sourceManifestSha256':s['sourceManifestSha256'],'actualSamples':len(SAMPLES),'sampleFrames':list(SAMPLES),'size':list(SIZE),'allOriginalNativeTicks':FRAMES,'exactSeekFrames':list(SEEKS),'nativeTickSha256':sha(read_file(folder,'native_ticks.json',MAX_JSON)),'normalizedTracksSha256':sha(read_file(folder,'normalized_tracks.json',MAX_JSON)),'staticTrack':normalized['staticReceipt'],'graspTrack':normalized['graspReceipt'],'continuousTrack':normalized['continuousReceipt'],'actualRasterSha256':sorted(seen),'cartonRasterWitness':witness,'introductionDepthMaskMeasured':False,'fullStoryVerified':False,'liveRouteAuthorized':False,'fullVideoRendered':False,'scope':'exact literal fixed actor/table/slim-carton candidate only; independent actual native physics/original clock + two smoke JPEGs, not a general story or depth visibility approval'}

def collect(page,folder,errors):
    shots,pm,s=expected_bundle();write(folder,'plan.json',shots);write(folder,'plan_meta.json',pm);write(folder,'sample_schedule.json',s)
    meta=page.evaluate('q=>window.setup(q)',shots[0]);rows=page.evaluate('()=>window.wavePickupChainAudit()');normalized=check_tracks(shots[0],meta,rows)
    if errors:raise ValueError('Actual native browser error: '+str(errors))
    for q in shots:
        nc.validate_native_meta(q,meta)
        if jbytes(page.evaluate('q=>window.setup(q)',q))!=jbytes(meta):raise ValueError('Native per-caption setup reset exact shared world/actor')
    seeks=[]
    for n in SEEKS:seeks.append(page.evaluate('n=>window.advanceWavePickupChain(n)',n))
    check_seeks(seeks,rows)
    for name,value in [('native_meta.json',meta),('native_ticks.json',rows),('native_seeks.json',seeks),('normalized_tracks.json',normalized)]:write(folder,name,value)
    samples=[]
    for x in s['samples']:
        q=shots[x['shot']];n=x['frame'];res=page.evaluate('([q,i,off])=>window.drawFrame(q,i,off)',[q,x['shotLocalFrame'],q['start']-q['rocketbox_group']]);data=base64.b64decode(res.pop('jpeg'),validate=True);nc.validate_native_sample(q,meta,res,rows[n]);h=image_info(data,SIZE);v=carton_raster_witness(data,rows[n],SIZE)
        if errors:raise ValueError('Actual native browser error: '+str(errors))
        (folder/x['file']).write_bytes(data);samples.append({'sample':x,'row':res,'sha256':h,'bytes':len(data),'cartonWitness':v});print('Actual native wave-pickup raster',n,x['stage'],SIZE,flush=True)
    write(folder,'native_samples.json',samples);return audit(folder)

def render(folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=False)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)));Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as p:
            kw={'args':['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'],'headless':True}
            if os.environ.get('CHROMIUM_PATH'):kw['executable_path']=os.environ['CHROMIUM_PATH']
            browser=p.chromium.launch(**kw)
            try:
                page=browser.new_page(viewport={'width':SIZE[0],'height':SIZE[1]});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin+'/','data:','blob:')) else r.abort());page.goto(origin+'/'+PAGE);page.wait_for_function('window.ready===true',timeout=180000);return collect(page,folder,errors)
            finally:browser.close()
    finally:server.shutdown()

def audit_existing_native_states(source):
    """Validate genuine prior no-raster native export only; never claim smoke raster."""
    if source.is_symlink() or not source.is_file() or not 0<source.stat().st_size<=MAX_JSON:raise ValueError('Missing bounded prior native state export')
    with gzip.open(source,'rb') as f:b=f.read(MAX_JSON+1)
    if len(b)>MAX_JSON:raise ValueError('Oversized prior native states')
    D=json.loads(b);shots,pm,s=expected_bundle();q=shots[0];m=D['meta'];rows=D['rows'];tracks=check_tracks(q,m,rows,(432,768));check_seeks(D['seeks'],rows);return {'status':'existing_actual_no_raster_native_states_audited','allOriginalNativeTicks':FRAMES,'exactSeekFrames':list(SEEKS),'planId':pm['plan_id'],'sourceManifestSha256':s['sourceManifestSha256'],'normalizedTracks':tracks,'actualSamples':0,'fullVideoRendered':False,'liveRouteAuthorized':False}

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('render','plan'):
        a=sub.add_parser(cmd);a.add_argument('folder',type=Path)
    a=sub.add_parser('audit');a.add_argument('folder',type=Path);a.add_argument('receipt',type=Path)
    a=sub.add_parser('audit-existing-native-states');a.add_argument('source',type=Path);a.add_argument('receipt',type=Path)
    a=p.parse_args()
    if a.cmd=='plan':
        shots,meta,s=expected_bundle();a.folder.mkdir(parents=True,exist_ok=False);write(a.folder,'plan.json',shots);write(a.folder,'plan_meta.json',meta);write(a.folder,'sample_schedule.json',s)
    elif a.cmd=='render':print(json.dumps(render(a.folder),indent=2))
    else:
        receipt=audit(a.folder) if a.cmd=='audit' else audit_existing_native_states(a.source);a.receipt.parent.mkdir(parents=True,exist_ok=True);a.receipt.write_bytes(jbytes(receipt));print('Independent audit PASS',receipt['status'],flush=True)
if __name__=='__main__':main()
