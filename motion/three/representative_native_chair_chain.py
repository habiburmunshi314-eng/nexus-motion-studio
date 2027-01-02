"""Code-owned persistent-world candidate sampled proof, never arbitrary user input.

The fixed sequence is one shared 392-tick native world. Full local evidence has
15 representative rasters; the optional independent public worker smoke has
two revised cushion-contact frames and all original non-render state ticks.
Neither mode renders or concatenates a complete video. There is no live
generic route release here. Route-specific physical evidence and independent
world-track evidence must both pass before a sample proof receipt is emitted.
"""
from __future__ import annotations
import argparse,base64,hashlib,io,json,math,os,sys
from copy import deepcopy
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from native_scene_track import VERSION as TRACK_VERSION,validate_track,validate_introductions
VERSION='native-shared-world-chair-chain-proof-v1'
FRAMES=392
ROUTE='rocketbox_chair_chain'
PAGE='rocketbox_chair_chain.html'
GEOMETRY_SHA='0baa7b04179b550d64f3656cdb673ae1cd9b0cd9aa2cc5ba6558243875fc0bd3'
FULL_SAMPLES=(0,24,29,30,89,90,154,155,219,220,260,304,305,343,391)
SMOKE_SAMPLES=(378,391)
SIZES={'local':((432,768),(360,640)),'smoke':((1080,1920),)}
MAX_JSON=24_000_000
MAX_JPEG=8_000_000
FILES=('plan.json','plan_meta.json','sample_schedule.json','native_meta.json','native_ticks.json','native_samples.json')

def jbytes(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()

def digest(data):return hashlib.sha256(data).hexdigest()

def read_file(folder,name,max_bytes):
    p=folder/name
    if p.is_symlink() or not p.is_file() or not 0<p.stat().st_size<=max_bytes:
        raise ValueError('Missing, linked, empty or oversized native proof artifact: '+name)
    return p.read_bytes()

def read(folder,name):return json.loads(read_file(folder,name,MAX_JSON))

def write(folder,name,value):
    data=jbytes(value)
    if len(data)>MAX_JSON:raise ValueError('Native proof data too large')
    (folder/name).write_bytes(data)

def frame_name(n):return f'frame-{n:04d}.jpg'

def expected_bundle(mode):
    import chair_chain_candidate as c
    if mode not in SIZES:raise ValueError('Only exact local proof or independent smoke supported')
    shots,meta=c.build_candidate()
    c.validate_candidate_plan(shots,meta)
    resolved=c.resolve_fixed_proof_route(shots,meta)
    if resolved.get('route')!=ROUTE or resolved.get('page')!=PAGE or resolved.get('live_route_authorized') is not False:
        raise ValueError('Unreviewed fixed proof source or live authorization')
    if meta['frames']!=FRAMES or meta['proof'] or meta['routes']!=[ROUTE]*len(shots) or len(shots)!=6:
        raise ValueError('Incorrect fixed candidate full timeline')
    frames=FULL_SAMPLES if mode=='local' else SMOKE_SAMPLES
    samples=[]
    for n in frames:
        matches=[(i,q) for i,q in enumerate(shots) if q['start']<=n<q['start']+q['frames']]
        if len(matches)!=1:raise ValueError('Sample not on exact original caption clock')
        i,q=matches[0];samples.append({'frame':n,'shot':i,'shotLocalFrame':n-q['start'],
                                       'stage':q['chair_chain_stage'],'file':frame_name(n)})
    schedule={'version':VERSION,'mode':mode,'frames':list(frames),'count':len(frames),'fullFrames':FRAMES,
              'originalClock':True,'oneWorld':True,'plan_id':meta['plan_id'],'samples':samples,
              'fullVideoRendered':False}
    return shots,meta,schedule

def track_spec(q,plan_meta):
    g=plan_meta['scene_graph_requirements'];a=g['actor'];o=g['objects'][0]
    if o['id']!='chair-01' or o['mobility']!='static' or o['lifetime']!=[0,FRAMES] or o['anchor_m']!=q['chair_anchor_m']:
        raise ValueError('Expected one initially present fixed chair from exact plan')
    return {'version':TRACK_VERSION,'frames':FRAMES,'worldId':q['scene_state_world_id'],
            'actor':{'id':a['id'],'sourceModelSha256':a['source_model_sha256'],'sourceAnimationSha256':a['source_animation_sha256']},
            'objects':[{'id':o['id'],'kind':'chair','geometrySha256':GEOMETRY_SHA,
                        'anchor':o['anchor_m'],'yaw':o['yaw_rad'],'minGroundedLegs':4,'lifetime':o['lifetime']}],
            'maxRootStepM':.08,'maxYawStepRad':.08}

def check_visibility(v,n,m):
    if not isinstance(v,dict) or v.get('world')!=m.get('world') or v.get('actor')!=m.get('actor') or type(v.get('frame')) is not int or v['frame']!=n:
        raise ValueError('Depth visibility belongs to wrong actual world/actor/frame')
    result={}
    for name in ('actorVisibility','chairVisibility'):
        item=v.get(name)
        if not isinstance(item,dict):raise ValueError('Missing actual depth visibility of '+name)
        a,p,r=item.get('actorPixels'),item.get('visiblePixels'),item.get('ratio')
        if type(a) is not int or type(p) is not int or not 35<=a<=96*170 or not 0<=p<=min(96*170,a+3) or type(r) not in (int,float) or not math.isfinite(r) or abs(r-min(1,p/a))>1e-8:
            raise ValueError('Invalid native depth mask count/ratio')
        if name=='actorVisibility':
            need=(200,.90)
            if a<need[0] or r<need[1]:raise ValueError('Actor not adequately visible: '+str(item))
        else:
            # Earlier establishing proof requires visibly identifiable chair.
            # A seated actor naturally occludes some seat/backrest, so later
            # frames use a smaller absolute visible threshold, not total occlusion.
            min_pixels,min_ratio=(40,.60) if n in (0,24) else (20,.30) if n<342 else (12,.15)
            if p<min_pixels or r<min_ratio:raise ValueError('Persistent chair poorly visible: '+str(item))
        result[name]={'actorPixels':a,'visiblePixels':p,'ratio':r}
    return {'world':v['world'],'actor':v['actor'],'frame':n,**result}

def image_info(data,mode):
    from PIL import Image,ImageStat
    if not 0<len(data)<=MAX_JPEG:raise ValueError('Native JPEG size invalid')
    with Image.open(io.BytesIO(data)) as im:
        if im.format!='JPEG' or im.size not in SIZES[mode]:raise ValueError('Native JPEG dimensions or format invalid')
        size=list(im.size);im.verify()
    with Image.open(io.BytesIO(data)) as im:
        if max(ImageStat.Stat(im.convert('RGB').resize((32,32))).stddev)<4:raise ValueError('Blank native proof raster')
    return size,digest(data)

def check_sample(c,q,s,raw,m,tick):
    i=s['shotLocalFrame'];off=q['start'];n=s['frame']
    if not isinstance(raw,dict) or raw.get('sceneState')!=tick.get('sceneState') or raw.get('pose')!=tick.get('pose') or raw.get('cameraProof')!=tick.get('cameraProof'):
        raise ValueError('Native sample actual world pose/camera does not match original state')
    if raw.get('chain')!={k:v for k,v in tick.items() if k!='cameraProof'}:
        raise ValueError('Native sample differs from the full native state row')
    return c.validate_native_sample(q,i,off,raw,m,tick)

def audit(folder):
    import chair_chain_candidate as c
    s=read(folder,'sample_schedule.json');mode=s.get('mode')
    shots,pm,expected=expected_bundle(mode)
    if read(folder,'plan.json')!=shots or read(folder,'plan_meta.json')!=pm or s!=expected:
        raise ValueError('Changed code-owned plan, caption, clock or sample schedule')
    if {p.name for p in folder.iterdir()}!=set(FILES+tuple(x['file'] for x in s['samples'])):
        raise ValueError('Unexpected or missing native proof artifact')
    m=read(folder,'native_meta.json');rows=read(folder,'native_ticks.json')
    samples=read(folder,'native_samples.json')
    for q in shots:c.validate_native_meta(q,m)
    # The original 15 local images precede the stricter triangle-pad fix.
    # They are still genuine visual baseline evidence, never corrected physics.
    if mode=='local':
        c.validate_native_baseline_ticks(shots,m,rows)
    else:c.validate_native_ticks(shots,m,rows)
    generic=validate_track(track_spec(shots[0],pm),[x['sceneState'] for x in rows])
    if not isinstance(samples,list) or len(samples)!=s['count']:
        raise ValueError('Missing actual native raster samples')
    seen=set();vis=[];sizes=set()
    for n,(expected_sample,rec) in enumerate(zip(s['samples'],samples)):
        if rec.get('sample')!=expected_sample:raise ValueError('Native raster sample identity changed')
        x=expected_sample;q=shots[x['shot']];f=x['frame']
        data=read_file(folder,x['file'],MAX_JPEG);size,h=image_info(data,mode)
        if rec.get('sha256')!=h or rec.get('bytes')!=len(data) or h in seen:raise ValueError('Duplicate/changed actual native JPEG')
        sizes.add(tuple(size));seen.add(h)
        check_sample(c,q,x,rec['row'],m,rows[f])
        vis.append(check_visibility(rec['visibility'],f,m))
    if len(sizes)!=1:raise ValueError('Mixed native raster resolution')
    introduction=None
    if mode=='local':
        masks=[{'worldId':v['world'],'frame':v['frame'],'objectId':'chair-01',
                'visiblePixels':v['chairVisibility']['visiblePixels'],'totalPixels':v['chairVisibility']['actorPixels'],
                'ratio':v['chairVisibility']['ratio']} for v in vis]
        introduction=validate_introductions(track_spec(shots[0],pm),masks)
    return {'status':'one_world_original_visual_baseline_audited' if mode=='local' else 'one_world_revised_native_smoke_audited',
            'version':VERSION,'mode':mode,'plan_id':pm['plan_id'],
            'actual_samples':s['count'],'sample_frames':s['frames'],'size':list(next(iter(sizes))),
            'all_original_native_ticks':FRAMES,'native_tick_sha256':digest(read_file(folder,'native_ticks.json',MAX_JSON)),
            'depth_visibility':vis,'actual_raster_sha256':sorted(seen),'scene_track':generic,
            'introduction_visibility':introduction,
            'full_story_verified':False,'live_route_authorized':False,'full_video_rendered':False,
            'revised_deep_pad_physics_verified':mode=='smoke',
            'scope':'original 15 local visual baseline, initial physical receipt lacked deep triangle pad support check' if mode=='local' else 'exact reviewed revised shared-world native 392 states, 2 corrected cushion rasters; no broad story, production or movable-object release'}

SOFT_REVISION_FIELDS={'deepPadTriangleHits','softPadContactTriangles','supportNearTriangles',
    'clippedSurfaceMinimum','clippedSurfaceTriangles','padViolations','penetration',
    'seatContact','seatGap','vertexSeatGap','padCompression'}

def compare_soft_revision(old_rows,new_rows,old_meta,new_meta):
    # The old images are real images of the earlier cushion calculation,
    # never re-labeled revised. Only measured pad deformation/contact and
    # projected chair extrema may change; actor and camera may not move.
    if old_meta!=new_meta:raise ValueError('Revision changed measured immutable world/actor/geometry metadata')
    if len(old_rows)!=FRAMES or len(new_rows)!=FRAMES:raise ValueError('Missing original or revised tick')
    changed=[];max_delta=0.0
    for n,(a,b) in enumerate(zip(old_rows,new_rows)):
        x,y=deepcopy(a),deepcopy(b)
        for r in (x,y):
            for k in SOFT_REVISION_FIELDS:r['chairClearance'].pop(k,None)
            for obj in r['sceneState']['objects']:obj.pop('padCompression',None)
            for k in ('maxChairX','maxChairY'):r['cameraProof'].pop(k,None)
        if x!=y:raise ValueError('Cushion revision changed actor/world/camera/hard state at original frame '+str(n))
        for k in ('maxChairX','maxChairY'):
            u,v=a['cameraProof'][k],b['cameraProof'][k]
            if not isinstance(v,(int,float)) or not math.isfinite(v) or abs(u-v)>.020 or v>.90:raise ValueError('Excess chair projection change')
        old_c=a['chairClearance']['padCompression'];new_c=b['chairClearance']['padCompression']
        if not 0<=new_c<=.020 or new_c!=b['sceneState']['objects'][0]['padCompression']:
            raise ValueError('Unbounded or inconsistent native cushion compression')
        if n<305 and new_c!=old_c:raise ValueError('Pre-seat cushion geometry unexpectedly changed')
        if new_c!=old_c:changed.append(n);max_delta=max(max_delta,abs(new_c-old_c))
    return {'status':'same_actor_and_world_retained_across_cushion_revision',
            'changed_cushion_frames':changed,'max_cushion_change_m':max_delta,
            'original_images_are_revised':False}

def audit_revision(baseline_folder,revised_folder):
    import chair_chain_candidate as c
    baseline=audit(baseline_folder)
    if baseline['mode']!='local':raise ValueError('Expected original local raster baseline')
    shots,pm,_=expected_bundle('local')
    if read(revised_folder,'plan.json')!=shots or read(revised_folder,'plan_meta.json')!=pm:
        raise ValueError('Revised physics changed exact original plan')
    old_m=read(baseline_folder,'native_meta.json');m=read(revised_folder,'native_meta.json')
    old_rows=read(baseline_folder,'native_ticks.json');rows=read(revised_folder,'native_ticks.json')
    for q in shots:c.validate_native_meta(q,m)
    revised=c.validate_native_ticks(shots,m,rows)
    tr=validate_track(track_spec(shots[0],pm),[r['sceneState'] for r in rows])
    delta=compare_soft_revision(old_rows,rows,old_m,m)
    return {'status':'local_visual_baseline_and_revised_native_physics_audited',
            'full_story_verified':False,'live_route_authorized':False,
            'original_local_visual_baseline':baseline,'revised_physics':revised,
            'revised_scene_track':tr,'revised_tick_sha256':digest(read_file(revised_folder,'native_ticks.json',MAX_JSON)),
            'delta':delta,'revised_public_smoke_pending':True}

def import_local(source,folder):
    # Local agent's verified native browser export; copy bytes only, no rerender.
    shots,pm,s=expected_bundle('local')
    if read(source,'plan.json')!=shots or read(source,'plan_meta.json')!=pm:
        raise ValueError('Local native export not using exact original candidate plan')
    records=read(source,'native_samples.json')
    if not isinstance(records,list) or len(records)!=len(FULL_SAMPLES):
        raise ValueError('Local export missing representative frames')
    prepared=[]
    for expected,r in zip(s['samples'],records):
        f=expected['frame'];name=f'{f:03d}.jpg'
        if r.get('frame')!=f or r.get('shot')!=expected['shot'] or r.get('shotLocalFrame')!=expected['shotLocalFrame'] or r.get('file')!=name:
            raise ValueError('Local raster not at requested original frame/caption')
        data=read_file(source,name,MAX_JPEG)
        _,h=image_info(data,'local')
        if r.get('sha256')!=h:raise ValueError('Local raster digest differs')
        prepared.append((expected,data,{'sample':expected,'row':r['row'],
                         'visibility':r['visibility'],'sha256':h,'bytes':len(data)}))
    folder.mkdir(parents=True,exist_ok=False)
    for name in ('plan.json','plan_meta.json','native_meta.json','native_ticks.json'):
        (folder/name).write_bytes(read_file(source,name,MAX_JSON))
    write(folder,'sample_schedule.json',s)
    for expected,data,_ in prepared:(folder/expected['file']).write_bytes(data)
    write(folder,'native_samples.json',[x[2] for x in prepared])
    return audit(folder)


def collect(page,folder,mode,errors):
    import chair_chain_candidate as c
    shots,pm,s=expected_bundle(mode)
    write(folder,'plan.json',shots);write(folder,'plan_meta.json',pm);write(folder,'sample_schedule.json',s)
    m=page.evaluate('q=>window.setup(q)',shots[0])
    c.validate_native_meta(shots[0],m)
    rows=page.evaluate('()=>window.chairChainAudit()')
    if errors:raise ValueError('Native browser errors: '+str(errors))
    c.validate_native_ticks(shots,m,rows)
    validate_track(track_spec(shots[0],pm),[x['sceneState'] for x in rows])
    write(folder,'native_meta.json',m);write(folder,'native_ticks.json',rows)
    samples=[]
    for x in s['samples']:
        q=shots[x['shot']];f=x['frame']
        if page.evaluate('q=>window.setup(q)',q)!=m:raise ValueError('Native setup re-created shared scene or actor at caption beat')
        if page.evaluate('n=>window.advanceChairChain(n)',f)!=rows[f]:raise ValueError('Native direct seek differs from original cached state')
        res=page.evaluate('([q,i,off])=>window.drawFrame(q,i,off)',[q,x['shotLocalFrame'],q['start']])
        data=base64.b64decode(res.pop('jpeg'),validate=True)
        size,h=image_info(data,mode);check_sample(c,q,x,res,m,rows[f])
        vis=page.evaluate('()=>window.measureChairChainVisibility()');check_visibility(vis,f,m)
        if errors:raise ValueError('Native browser errors: '+str(errors))
        (folder/x['file']).write_bytes(data)
        samples.append({'sample':x,'row':res,'visibility':vis,'sha256':h,'bytes':len(data)})
        print('Actual native single-world raster',f,x['stage'],size,flush=True)
    write(folder,'native_samples.json',samples)
    return audit(folder)

def render(folder,mode,size):
    from playwright.sync_api import sync_playwright
    if mode not in SIZES or tuple(size) not in SIZES[mode]:raise ValueError('Invalid bounded proof mode/size')
    folder.mkdir(parents=True,exist_ok=False)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            kw={'args':['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'],'headless':True}
            if os.environ.get('CHROMIUM_PATH'):kw['executable_path']=os.environ['CHROMIUM_PATH']
            browser=p.chromium.launch(**kw)
            try:
                page=browser.new_page(viewport={'width':size[0],'height':size[1]})
                errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{server.server_port}/{PAGE}')
                page.wait_for_function('window.ready',timeout=180000)
                return collect(page,folder,mode,errors)
            finally:browser.close()
    finally:server.shutdown()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('render','plan'):
        x=sub.add_parser(cmd);x.add_argument('folder',type=Path);x.add_argument('--mode',choices=tuple(SIZES),required=True)
    x=sub.add_parser('audit');x.add_argument('folder',type=Path);x.add_argument('receipt',type=Path)
    x=sub.add_parser('import-local');x.add_argument('source',type=Path);x.add_argument('folder',type=Path);x.add_argument('receipt',type=Path)
    x=sub.add_parser('audit-revision');x.add_argument('baseline',type=Path);x.add_argument('revised',type=Path);x.add_argument('receipt',type=Path)
    a=p.parse_args()
    if a.cmd=='plan':
        a.folder.mkdir(parents=True,exist_ok=False);q,m,s=expected_bundle(a.mode)
        write(a.folder,'plan.json',q);write(a.folder,'plan_meta.json',m);write(a.folder,'sample_schedule.json',s)
    elif a.cmd=='render':print(json.dumps(render(a.folder,a.mode,SIZES[a.mode][0]),indent=2))
    else:
        result=import_local(a.source,a.folder) if a.cmd=='import-local' else audit_revision(a.baseline,a.revised) if a.cmd=='audit-revision' else audit(a.folder);a.receipt.parent.mkdir(parents=True,exist_ok=True)
        a.receipt.write_bytes(jbytes(result));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
