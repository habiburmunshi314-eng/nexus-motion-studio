"""Fixed synthetic NEXUS original-clock walk proof, not a video renderer.

Render twelve real native frames only, replay every original authored gait
contact tick using the existing native route, and audit separate JPG/JSON
artifacts. No inputs accept scripts, assets, URLs, or route choices.
"""
from __future__ import annotations
import argparse
import base64
from functools import partial
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import io
import json
from pathlib import Path
import sys
from threading import Thread

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from plan_lab_job import build
from representative_frames import schedule
from scene_route import route_world_key
from shard_contract import segments
from rocketbox_walk_contract import (
    eligible_walk, verify_walk_meta, verify_walk_row, verify_compact_walk_row,
    verify_walk_step, verify_summary, verify_audit, walk_pose,
    integer, number, bounded, vec,
)

SCRIPT='In a dry forest in daylight, an adult man walks along the trail.'
SIZE=(1080,1920)
BUDGET=12
ROUTE='rocketbox_walk'
FULL_FRAMES=151
VERSION='fixed-native-walk-representative-v1'
STATUS='representative_walk_native_samples_rendered'
PLAN_FILES=('plan.json','schedule.json','lab_plan_manifest.json')
REPORT_FILES=('native_samples.json','native_walk_ticks.json')
MAX_JPEG_BYTES=8_000_000
MAX_JSON_BYTES=4_000_000

def _digest(data):
    return sha256(data).hexdigest()

def _json_bytes(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False).encode('utf-8')

def _read_file(folder,name,limit):
    p=folder/name
    if p.is_symlink() or not p.is_file() or not 0<p.stat().st_size<=limit:
        raise ValueError('Missing, linked, empty or oversized proof artifact: '+name)
    return p.read_bytes()

def _read_json(folder,name):
    return json.loads(_read_file(folder,name,MAX_JSON_BYTES))

def _new_dir(folder):
    folder.mkdir(parents=True,exist_ok=False)

def _save_json(folder,name,value):
    (folder/name).write_bytes(_json_bytes(value))

def expected_bundle():
    """Rebuild the unabridged immutable synthetic plan, never smoke cap it."""
    shots,_,meta=build(SCRIPT)
    if meta['proof'] or meta['frames']!=FULL_FRAMES or meta['routes']!=[ROUTE,ROUTE]:
        raise ValueError('Fixed synthetic full-plan route/clock changed; re-review proof')
    if not all(eligible_walk(q) for q in shots) or len({route_world_key(q) for q in shots})!=1:
        raise ValueError('Fixed synthetic walk requires one exact authored world')
    result=schedule(shots,meta,BUDGET)
    sample_frames=[r['frame'] for r in result['samples']]
    if result['sample_count']!=BUDGET or sample_frames!=sorted(set(sample_frames)) or result['worlds_total']!=1 or result['worlds_covered']!=1:
        raise ValueError('Fixed representative plan is incomplete')
    # Need both sides of the real shot seam and both timeline ends.
    if not {0,shots[1]['start']-1,shots[1]['start'],FULL_FRAMES-1}<=set(sample_frames):
        raise ValueError('Representative schedule omitted a native caption/camera edge')
    if 'rocketbox_group' not in shots[0] or shots[0]['rocketbox_group']!=0:
        raise ValueError('Fixed synthetic world origin changed')
    return {'plan.json':shots,'schedule.json':result,'lab_plan_manifest.json':meta}

def create_plan(folder):
    bundle=expected_bundle()
    _new_dir(folder)
    for name,value in bundle.items():_save_json(folder,name,value)
    return bundle

def read_bundle(folder):
    expected=expected_bundle()
    for name,value in expected.items():
        if _read_json(folder,name)!=value:
            raise ValueError('Changed fixed native proof plan or schedule: '+name)
    return expected

def frame_name(sample):
    return f"frame-{sample['frame']:04d}.jpg"

def sample_segment(plan,sample):
    n=sample['frame']
    found=list(segments(plan,n,n+1,route_world_key))
    if len(found)!=1:raise ValueError('Invalid sample segment')
    seg=found[0]
    if (seg['shot'],seg['start'],seg['end'],seg['global_start'],seg['global_end'])!=(sample['shot'],sample['shot_local_frame'],sample['shot_local_frame']+1,n,n+1):
        raise ValueError('Sample differs from original full-plan clock')
    if seg['offset']+seg['start']!=n:
        raise ValueError('One-world fixed sample seek changed')
    return seg

def verify_world(q,meta):
    verify_walk_meta(q,meta)
    world=json.loads(meta['world'])
    wanted=[q['rocketbox_version'],q['layout'],q['rocketbox_group'],
            q['rocketbox_frames'],q['rocketbox_asset'],q['rocketbox_clip'],q['actor_profile']]
    if world!=wanted:raise ValueError('Native world differs from the original planned route')
    return meta

def verify_tick(row,n,meta,previous=None):
    """Non-raster native gait evidence; never synthesize camera proof for it."""
    if not isinstance(row,dict) or type(row.get('frame')) is not int or row['frame']!=n:
        raise ValueError('Missing, duplicate or reordered native gait tick')
    if row.get('cycles')!=n//36 or not number(row.get('phase')) or abs(row['phase']-(n%36)/30)>1e-7:
        raise ValueError('Native gait source phase changed')
    walk_pose(row.get('pose'))
    summary=verify_summary(row.get('summary'),n)
    hip=row.get('hip');pos=row.get('position');c=row.get('correction')
    correction=row.get('stepCorrection');total=row.get('totalHorizontalCorrection')
    import math
    if not vec(hip,3) or not vec(pos,3) or not bounded(c,-.04,.04) or abs(pos[1]-c)>1e-7 or not bounded(hip[0],-.9,.9) or not bounded(hip[2],-3.3,7.3) or not vec(correction,2) or math.hypot(*correction)>.014001 or not vec(total,2) or math.hypot(*total)>.45 or not bounded(row.get('step'),0,.075):
        raise ValueError('Native non-raster root or correction bounds failed')
    contacts=row.get('contact')
    if not isinstance(contacts,dict) or set(contacts)!=set(('left','right')):
        raise ValueError('Native gait missing sole contact')
    support=0;gaps=[]
    for side,v in contacts.items():
        p=v.get('minPoint');ground=v.get('groundPoint');gap=v.get('minGap')
        phase=v.get('phase');count=v.get('contactVertices');samples=v.get('samples')
        if not vec(p,3) or not vec(ground,3) or not bounded(gap,-.002,.13) or abs(p[0]-ground[0])>1e-7 or abs(p[2]-ground[2])>1e-7 or abs(ground[1])>1e-7 or abs(p[1]-ground[1]-gap)>1e-7 or samples!=meta['soleSamples'][side] or phase not in ('contact','swing') or not integer(count) or not 0<=count<=samples or (phase=='contact')!=(count>0):
            raise ValueError('Native non-raster actual sole evidence failed')
        if phase=='contact':
            support+=1
            if gap>.014:raise ValueError('Native planted shoe too high')
        gaps.append(gap)
    if support not in (1,2) or support!=row.get('supportCount') or abs(min(gaps))>.002:
        raise ValueError('Native gait has no supporting sole')
    if not integer(row.get('slipSamples')) or row['slipSamples']<0 or not bounded(row.get('slipMax'),0,.022) or not bounded(row.get('slipMedian'),0,row['slipMax']) or not bounded(row.get('contactDrift'),0,.055):
        raise ValueError('Native non-raster contact drift failed')
    if (summary['maxCorrection']+1e-8<abs(c) or summary['maxRootHorizontalCorrection']+1e-8<math.hypot(*total) or summary['maxStep']+1e-8<row['step'] or summary['maxSlip']+1e-8<row['slipMax'] or summary['maxContactDrift']+1e-8<row['contactDrift'] or summary['commonContactSamples']<row['slipSamples']):
        raise ValueError('Native gait summary disagrees with observed tick')
    if previous is not None:verify_walk_step(previous,row)
    elif n==0:
        if summary['commonContactSamples']!=row['slipSamples'] or summary['singleSupport']!=int(support==1) or summary['doubleSupport']!=int(support==2) or any(summary['contactFrames'][s]!=int(contacts[s]['phase']=='contact') for s in contacts):
            raise ValueError('Native gait did not begin at tick zero')
    return row

def _raw_from_sample(row):
    raw={k:v for k,v in row.items() if k not in ('pose','poseValues','camera','triangles')}
    raw['pose']=row.get('poseValues')
    return raw

def verify_jpeg(data):
    from PIL import Image, ImageStat
    if not 0<len(data)<=MAX_JPEG_BYTES:raise ValueError('Invalid native JPEG size')
    with Image.open(io.BytesIO(data)) as im:
        if im.format!='JPEG' or im.size!=SIZE:
            raise ValueError('Expected original 1080x1920 native JPEG')
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        # Existing renderer rejects blank rasters. Here keep the test independent
        # of NumPy and require at least one nonuniform channel.
        stat=ImageStat.Stat(im.convert('RGB').resize((32,32)))
        if max(stat.stddev)<4:raise ValueError('Blank native proof raster')
    return _digest(data)

def collect(page,bundle,folder,errors):
    """Existing page setup/advance/draw only; exactly BUDGET canvas rasters."""
    plan=bundle['plan.json'];samples=bundle['schedule.json']['samples']
    ticks=[];rows=[];meta=None;active=None
    for sample in samples:
        seg=sample_segment(plan,sample);q=seg['q'];n=sample['frame']
        if active!=seg['shot']:
            current=verify_world(q,page.evaluate('q=>window.setup(q)',q))
            if meta is not None and current!=meta:raise ValueError('Native cast/world setup changed at caption seam')
            meta=current;active=seg['shot']
        start=len(ticks)
        newly=page.evaluate('([lo,hi])=>{const rows=[];for(let n=lo;n<hi;n++) rows.push(window.advanceRocketboxWalk(n));return rows;}',[start,n+1])
        if not isinstance(newly,list) or len(newly)!=n+1-start:raise ValueError('Missing native gait replay ticks')
        for row in newly:
            ticks.append(verify_tick(row,len(ticks),meta,ticks[-1] if ticks else None))
        res=page.evaluate('([q,i,offset])=>window.drawFrame(q,i,offset)',[q,seg['start'],seg['offset']])
        if errors:raise ValueError('Native scene browser errors: '+str(errors[:3]))
        compact=verify_walk_row(q,seg['start'],seg['offset'],res,meta)
        if _raw_from_sample(compact)!=ticks[n]:
            raise ValueError('Rendered pose differs from actual replayed native tick')
        data=base64.b64decode(res['jpeg'],validate=True);image=frame_name(sample)
        digest=verify_jpeg(data)
        (folder/image).write_bytes(data)
        rows.append({'sample':sample,'file':image,'byte_count':len(data),'sha256':digest,'native_row':compact})
        print(f'Native raster {len(rows)}/{BUDGET}: original frame {n}, shot {seg["shot"]}, clock {n/30:.3f}s',flush=True)
    # The existing route's cumulative audit measures actual shoe support/slip
    # from every tick advanced above, not just sparse rasterize calls.
    native_audit=verify_audit(page.evaluate('window.rocketboxWalkAudit()'),rows[-1]['native_row'],meta)
    if errors or len(ticks)!=FULL_FRAMES or len(rows)!=BUDGET:
        raise ValueError('Incomplete actual native proof')
    tick_bytes=_json_bytes(ticks)
    if len(tick_bytes)>MAX_JSON_BYTES:raise ValueError('Native tick evidence exceeds bounded artifact')
    (folder/'native_walk_ticks.json').write_bytes(tick_bytes)
    report={'version':VERSION,'status':STATUS,'plan_id':bundle['lab_plan_manifest.json']['plan_id'],
            'source_script_sha256':_digest(SCRIPT.encode()),'fps':30,'size':list(SIZE),
            'full_frames':FULL_FRAMES,'sample_count':BUDGET,'native_tick_count':len(ticks),
            'native_tick_sha256':_digest(tick_bytes),'native_meta':meta,
            'native_walk_audit':native_audit,'samples':rows,
            'concatenated_video':False,'all_frames_rasterized':False}
    _save_json(folder,'native_samples.json',report)
    return report

def render(plan_folder,folder):
    from playwright.sync_api import sync_playwright
    bundle=read_bundle(plan_folder)
    _new_dir(folder)
    for name,value in bundle.items():_save_json(folder,name,value)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    origin=f'http://127.0.0.1:{server.server_address[1]}/'
    errors=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
            try:
                page=browser.new_page(viewport={'width':SIZE[0],'height':SIZE[1]},device_scale_factor=1)
                page.route('**/*',lambda route:route.continue_() if route.request.url.startswith((origin,'blob:','data:')) else route.abort())
                page.on('pageerror',lambda error:errors.append(str(error)))
                page.on('console',lambda message:errors.append(message.text) if message.type=='error' else None)
                page.goto(origin+'rocketbox_walk.html',wait_until='domcontentloaded')
                page.wait_for_function('window.ready===true',timeout=360000)
                collect(page,bundle,folder,errors)
            finally:browser.close()
    finally:
        server.shutdown();server.server_close();thread.join(timeout=5)
    return audit(folder)

def audit(folder):
    bundle=read_bundle(folder);plan=bundle['plan.json'];samples=bundle['schedule.json']['samples']
    expected_files=set(PLAN_FILES+REPORT_FILES+tuple(map(frame_name,samples)))
    if {x.name for x in folder.iterdir()}!=expected_files:
        raise ValueError('Missing, duplicate, or unexpected native proof artifacts')
    report=_read_json(folder,'native_samples.json')
    expected={'version':VERSION,'status':STATUS,'plan_id':bundle['lab_plan_manifest.json']['plan_id'],
              'source_script_sha256':_digest(SCRIPT.encode()),'fps':30,'size':list(SIZE),
              'full_frames':FULL_FRAMES,'sample_count':BUDGET,'native_tick_count':FULL_FRAMES,
              'concatenated_video':False,'all_frames_rasterized':False}
    if any(report.get(k)!=v or type(report.get(k)) is not type(v) for k,v in expected.items()):
        raise ValueError('Wrong fixed native proof receipt or clock')
    meta=report.get('native_meta')
    for q in plan:verify_world(q,meta)
    tick_bytes=_read_file(folder,'native_walk_ticks.json',MAX_JSON_BYTES)
    if _digest(tick_bytes)!=report.get('native_tick_sha256'):
        raise ValueError('Native physics tick artifact digest changed')
    ticks=json.loads(tick_bytes)
    if not isinstance(ticks,list) or len(ticks)!=FULL_FRAMES:
        raise ValueError('Missing actual native gait ticks')
    for n,row in enumerate(ticks):verify_tick(row,n,meta,ticks[n-1] if n else None)
    rows=report.get('samples')
    if not isinstance(rows,list) or len(rows)!=BUDGET:
        raise ValueError('Missing representative native rows')
    image_hashes=set();pose_hashes=set()
    for sample,record in zip(samples,rows):
        if record.get('sample')!=sample or record.get('file')!=frame_name(sample):
            raise ValueError('Native sample IDs/route/world/clock mismatch')
        data=_read_file(folder,record['file'],MAX_JPEG_BYTES);h=verify_jpeg(data)
        if h!=record.get('sha256') or len(data)!=record.get('byte_count') or h in image_hashes:
            raise ValueError('Changed or duplicate native raster')
        image_hashes.add(h)
        seg=sample_segment(plan,sample)
        row=verify_compact_walk_row(seg['q'],seg['start'],seg['offset'],record['native_row'],meta)
        if _raw_from_sample(row)!=ticks[sample['frame']]:
            raise ValueError('Persisted native raster row differs from replayed tick')
        pose_hashes.add(row['pose'])
    if len(pose_hashes)<2:raise ValueError('Representative walking pose did not change')
    audit_row=verify_audit(report.get('native_walk_audit'),rows[-1]['native_row'],meta)
    return {'status':'native_original_clock_walk_samples_audited','version':VERSION,
            'plan_id':expected['plan_id'],'sample_count':BUDGET,'sample_frames':[x['frame'] for x in samples],
            'actual_raster_sha256':sorted(image_hashes),'native_tick_count':len(ticks),
            'native_tick_sha256':report['native_tick_sha256'],'native_world':meta['world'],
            'actor':meta['actor'],'asset':meta['asset'],'source_model_sha256':meta['modelSha256'],
            'source_animation_sha256':meta['animSha256'],'actual_slip_p95_m':audit_row['slipP95'],
            'actual_contact_drift_p95_m':audit_row['contactDriftP95'],'sampled_pose_count':len(pose_hashes),
            'full_video_rendered':False,'scope':'fixed synthetic authored flat-trail gait only; 12 visual samples plus all 151 contact ticks, not general physics or continuous visual QA'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    s=p.add_subparsers(dest='command',required=True)
    i=s.add_parser('plan');i.add_argument('output',type=Path)
    r=s.add_parser('render');r.add_argument('plan_dir',type=Path);r.add_argument('output',type=Path)
    a=s.add_parser('audit');a.add_argument('proof_dir',type=Path);a.add_argument('receipt',type=Path)
    args=p.parse_args()
    if args.command=='plan':print(json.dumps(create_plan(args.output)['schedule.json'],indent=2))
    elif args.command=='render':print(json.dumps(render(args.plan_dir,args.output),indent=2))
    else:
        result=audit(args.proof_dir)
        args.receipt.parent.mkdir(parents=True,exist_ok=True)
        with args.receipt.open('xb') as f:f.write(_json_bytes(result))
        print(json.dumps(result,indent=2))

if __name__=='__main__':main()
