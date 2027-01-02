"""Fixed synthetic contextual actor proof, 12 native samples, all state ticks.

Full original-clock story, one immutable source actor across three separate
authored action worlds. This is not a cross-action continuous-pose proof.
Only the code-owned synthetic story is accepted; never uploads user prose.
"""
from __future__ import annotations
import argparse
import base64
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import json
import math
import os
from pathlib import Path
import sys
from threading import Thread

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from plan_lab_job import build
from scene_route import validate_plan_routes,route_world_key
from shard_contract import plan_id,segments
from representative_frames import schedule
from representative_native_walk import (
    SIZE,MAX_JSON_BYTES,MAX_JPEG_BYTES,_digest,_json_bytes,_read_file,
    _read_json,_save_json,_new_dir,verify_jpeg,verify_tick as walk_tick,
    verify_world as walk_world,_raw_from_sample,frame_name,
)
from rocketbox_walk_contract import verify_walk_row,verify_compact_walk_row,verify_audit as walk_audit
import rocketbox_contract as wave
import rocketbox_sit_contract as sit

SCRIPT='In a dry forest in daylight, an adult man walks along the trail. He waves hello. Then he sits down on a chair.'
VERSION='fixed-native-context-original-clock-v1'
BUDGET=12
FULL_FRAMES=355
EXPECTED_ROUTES=['rocketbox_walk','rocketbox_walk','rocketbox','rocketbox_sit']
EXPECTED_WORLD_COUNTS=(151,86,118)
EXPECTED_FRAMES=(0,74,75,150,151,193,236,237,295,324,325,354)
PLAN_FILES=('plan.json','schedule.json','lab_plan_manifest.json')
REPORT_FILES=('native_context_samples.json','native_context_ticks.json')
ADAPTERS={'rocketbox_walk':('rocketbox_walk.html','advanceRocketboxWalk'),
          'rocketbox':('rocketbox_route.html','advanceRocketbox'),
          'rocketbox_sit':('rocketbox_sit.html','advanceRocketboxSit')}

def selection(plan,meta):
    s=schedule(plan,meta,BUDGET)
    # Existing scheduler covers all world and caption boundaries. Exchange
    # two redundant walking interior shots for the exact authored sit-to-idle
    # source seam (local 87/88), keeping all ends, wave center, sit middle.
    existing={x['frame']:x for x in s['samples']}
    template=existing[295]
    for n in (324,325):
        i=n-plan[3]['start']
        existing[n]={'frame':n,'shot':3,'shot_local_frame':i,'route':'rocketbox_sit',
            'world_digest':template['world_digest'],'range':{'start':n,'end':n+1}}
    chosen=[existing[n] for n in EXPECTED_FRAMES]
    return {**s,'samples':chosen,'selection_note':'existing original-clock schedule with two walk interior samples exchanged for reviewed sit-to-idle source seam 87/88'}

def worlds(plan,meta,sample_schedule):
    if meta.get('proof') or meta.get('plan_id')!=plan_id(plan):raise ValueError('Need exact unchanged contextual plan')
    if validate_plan_routes(plan,'mixed')!=meta.get('routes') or selection(plan,meta)!=sample_schedule:
        raise ValueError('Contextual route or original schedule changed')
    result=[];closed=set();cursor=0
    for seg in segments(plan,0,meta['frames'],route_world_key):
        q=seg['q'];route=meta['routes'][seg['shot']];key=route_world_key(q)
        if route not in ADAPTERS:raise ValueError('Unreviewed contextual sample route')
        if not result or result[-1]['key']!=key:
            if key in closed or seg['offset']!=0:raise ValueError('Noncontiguous contextual world')
            closed.add(key);result.append({'key':key,'route':route,'segments':[],'start':cursor,'count':0})
        w=result[-1]
        if w['route']!=route or seg['global_start']!=cursor or seg['offset']!=w['count']:
            raise ValueError('Changed contextual world clock')
        w['segments'].append(seg);w['count']+=q['frames'];cursor=seg['global_end']
    if cursor!=FULL_FRAMES or tuple(w['count'] for w in result)!=EXPECTED_WORLD_COUNTS or len(result)!=sample_schedule['worlds_covered'] or len(result)!=sample_schedule['worlds_total']:
        raise ValueError('Wrong contextual native world coverage')
    for w in result:
        w['samples']=[s for s in sample_schedule['samples'] if w['start']<=s['frame']<w['start']+w['count']]
        if len(w['samples'])<2 or w['samples'][0]['frame']!=w['start'] or w['samples'][-1]['frame']!=w['start']+w['count']-1:raise ValueError('Missing original contextual world ends')
        w['digest']=w['samples'][0]['world_digest']
        if any(s['route']!=w['route'] or s['world_digest']!=w['digest'] for s in w['samples']):raise ValueError('Wrong source world sample identity')
    return result

def expected_bundle():
    plan,_,meta=build(SCRIPT,semantic_context=True)
    if meta['frames']!=FULL_FRAMES or meta['routes']!=EXPECTED_ROUTES or meta['proof'] or ' '.join(q['text'] for q in plan)!=SCRIPT:
        raise ValueError('Fixed contextual fixture changed; re-review proof')
    if len({q['actor_profile']['id'] for q in plan})!=1 or {q['rocketbox_asset'] for q in plan}!={'Male_Adult_01'} or len({q['layout'] for q in plan})!=1:
        raise ValueError('Fixed contextual actor/source/layout changed')
    if [q.get('context_binding',{}).get('clip') for q in plan]!=[None,None,'wave','sit_idle']:
        raise ValueError('Fixed inherited context evidence changed')
    s=selection(plan,meta);ww=worlds(plan,meta,s)
    if len(s['samples'])!=BUDGET or [len(w['samples']) for w in ww]!=[4,3,5]:
        raise ValueError('Fixed contextual sample budget changed')
    return {'plan.json':plan,'schedule.json':s,'lab_plan_manifest.json':meta}

def create_plan(folder):
    b=expected_bundle();_new_dir(folder)
    for name,v in b.items():_save_json(folder,name,v)
    return b

def read_bundle(folder):
    b=expected_bundle()
    for name,v in b.items():
        if _read_json(folder,name)!=v:raise ValueError('Changed fixed contextual plan: '+name)
    return b

def shot_for(w,n):
    seg=next((s for s in w['segments'] if s['offset']<=n<s['offset']+s['q']['frames']),None)
    if seg is None:raise ValueError('No source shot for contextual native tick')
    return seg

def sample_location(w,s):
    n=s['frame']-w['start'];seg=shot_for(w,n);i=n-seg['offset']
    if (s['shot'],s['shot_local_frame'],s['range'])!=(seg['shot'],i,{'start':s['frame'],'end':s['frame']+1}):
        raise ValueError('Contextual sample differs from original shot/clock')
    return seg,n,i

def check_meta(route,q,m):
    if route=='rocketbox_walk':return walk_world(q,m)
    if route=='rocketbox':
        wave.validate_meta(q,m)
        wanted=[q['rocketbox_version'],q['layout'],q['rocketbox_group'],q['rocketbox_frames'],q['rocketbox_asset'],q['rocketbox_clip'],None,0,q['actor_profile']]
    elif route=='rocketbox_sit':
        sit.verify_meta(q,m)
        wanted=[q['rocketbox_version'],q['layout'],q['rocketbox_group'],q['rocketbox_frames'],q['rocketbox_asset'],q['rocketbox_clip'],q['actor_profile']]
    else:raise ValueError('Unsupported contextual source world')
    if json.loads(m['world'])!=wanted:raise ValueError('Native contextual source world changed')
    return m

def actors_same(metas):
    if not metas:raise ValueError('No contextual source actor evidence')
    expected={k:metas[0][k] for k in ('actor','asset','modelSha256','animSha256')}
    if any(any(m.get(k)!=v for k,v in expected.items()) for m in metas):
        raise ValueError('Native contextual recast or changed animation source')
    if len({m['world'] for m in metas})!=len(metas):
        raise ValueError('Different authored actions must retain distinct world clocks')
    return expected

def wave_tick(q,row,n,m,previous=None):
    # Existing native wave advances every fixed Biped clip tick with actual
    # measured grounded shoe geometry. Validate without fabricated camera.
    if row.get('frame')!=n or type(row.get('frame')) is not int or q.get('rocketbox_clip')!='wave' or row.get('propEvidence') is not None:
        raise ValueError('Unreviewed native stationary wave tick')
    time=row.get('time');correction=row.get('correction');drift=row.get('drift')
    if not wave.number(time) or abs(time-min(n/30,m['clipDuration']-1e-5))>1e-7 or not wave.bounded(correction,-.065,.065) or not wave.bounded(drift,0,.065):
        raise ValueError('Native wave clock/sole correction bounds failed')
    if row.get('position')!=[0,correction,0] or not wave.vector(row.get('hip'),3) or not wave.vector(row.get('head'),3) or not isinstance(row.get('hands'),list) or len(row['hands'])!=2 or not all(wave.vector(v,3) for v in row['hands']):
        raise ValueError('Malformed native wave actor transform')
    wave.pose_digest(row.get('pose'))
    soles=row.get('sole')
    if not isinstance(soles,dict) or set(soles)!=set(('left','right')):raise ValueError('Missing wave actual sole geometry')
    gaps=[]
    for side,v in soles.items():
        p,g,gap=v.get('minPoint'),v.get('groundPoint'),v.get('minGap')
        if not wave.vector(p,3) or not wave.vector(g,3) or not wave.bounded(gap,-.002,.045) or abs(p[0]-g[0])>1e-7 or abs(p[2]-g[2])>1e-7 or abs(g[1])>1e-7 or abs(p[1]-g[1]-gap)>1e-7 or v.get('samples')!=m['soleSamples'][side]:
            raise ValueError('Actual wave sole support ray failed')
        gaps.append(gap)
    if abs(min(gaps))>.002:raise ValueError('No supporting shoe in native wave')
    ps=row.get('proofSummary',{});old=previous['proofSummary'] if previous is not None else {'ticks':0,'maxPositiveSoleGap':0,'minSoleGap':0,'maxAbsCorrection':0,'maxToeDrift':0}
    want={'ticks':old['ticks']+1,'maxPositiveSoleGap':max(old['maxPositiveSoleGap'],*gaps),
          'minSoleGap':min(old['minSoleGap'],*gaps),'maxAbsCorrection':max(old['maxAbsCorrection'],abs(correction)),
          'maxToeDrift':max(old['maxToeDrift'],drift)}
    if ps.get('ticks')!=n+1 or set(ps)!=set(want) or any(not wave.number(ps.get(k)) or abs(ps[k]-v)>1e-8 for k,v in want.items()):
        raise ValueError('Native wave cumulative contact evidence skipped/changed')
    if previous is not None and previous['frame']+1!=n:raise ValueError('Discontinuous native wave clock')
    return row

def sit_tick(q,row,n,m,previous=None):
    # Source pose is directly evaluated at each authored tick, not an
    # integrated rigidbody simulation. Actual chair and sole rays are native.
    if type(row.get('frame')) is not int or row['frame']!=n or not 0<=n<sit.FRAMES or q.get('rocketbox_clip')!='sit_idle' or row.get('name')!=('sit_down_chair' if n<=87 else 'sit_chair_idle') or not sit.near(row.get('t'),n/30 if n<=87 else (n-87)/30):
        raise ValueError('Exact authored sit source clock changed')
    hip=row.get('hip')
    if not sit.vec(hip,3) or not sit.bound(hip[0],-.10,.10) or not sit.bound(hip[1],.52,.94) or not sit.bound(hip[2],-.51,.06) or not sit.bound(row.get('dy'),-.026,.026) or n==0 and hip[1]<.83 or n>=87 and not sit.bound(hip[1],.57,.65):
        raise ValueError('Actual sit root/transition bounds failed')
    foot=row.get('foot')
    if not isinstance(foot,dict) or set(foot)!=set(('left','right')):raise ValueError('Missing sit support evidence')
    gaps=[]
    for f in foot.values():
        p,g,gy=f.get('point'),f.get('gap'),f.get('groundY')
        if not sit.vec(p,3) or not sit.near(gy,0) or not sit.bound(g,-.001,.035) or not sit.near(p[1]-gy,g):
            raise ValueError('Actual sit sole support ray failed')
        gaps.append(g)
    if abs(min(gaps))>.001:raise ValueError('Native sit unsupported sole')
    s=row.get('seat',{});p=s.get('point');c=m['chair']
    if not sit.bound(s.get('compression'),0,.020) or not sit.near(s.get('padBottom'),c['top']-.055) or not sit.near(s.get('padTop'),c['top']-s['compression']) or not sit.bound(s.get('penetration'),0,.006) or s.get('backHits')!=0 or s.get('hardHits')!=[0]*7 or not sit.integer(s.get('samples')) or not sit.integer(s.get('contact')) or not 0<=s['contact']<=s['samples']<=m['vertexCounts']['seat']:
        raise ValueError('Actual native chair deform/contact bounds failed')
    if p is None:
        if n>=38 or s['samples']!=0 or s['contact']!=0 or s.get('gap') is not None or s.get('seatY') is not None or s['compression']!=0:
            raise ValueError('Missing required native seat contact')
    else:
        if not sit.vec(p,3) or abs(p[0]-c['cx'])>.251 or abs(p[2]-c['cz'])>.201 or not sit.near(s.get('seatY'),s['padTop']) or not sit.bound(s.get('gap'),-.006,1) or not sit.near(p[1]-s['seatY'],s['gap']) or n>=38 and (abs(s['gap'])>.006 or s['contact']<3) or not sit.near(s['compression'],max(0,min(.020,c['top']-p[1]-.002)),1e-7):
            raise ValueError('Actual native chair contact/deformation ray failed')
    sit.pose_digest(row.get('pose'))
    if previous is not None:sit.verify_step(previous,row)
    return row

def check_tick(route,q,row,n,m,prior=None):
    if route=='rocketbox_walk':return walk_tick(row,n,m,prior)
    if route=='rocketbox':return wave_tick(q,row,n,m,prior)
    if route=='rocketbox_sit':return sit_tick(q,row,n,m,prior)
    raise ValueError('Unreviewed actor tick route')

def wave_raw(r):
    return {'frame':r['frame'],'time':r['time'],'correction':r['correction'],'sole':r['sole'],
            'drift':r['drift'],'position':r['position'],'hip':r['hip'],'head':r['head'],'hands':r['hands'],
            'pose':r['poseValues'],'proofSummary':r['summary']}

def check_sample(route,q,n,i,offset,res,m,tick):
    if route=='rocketbox_walk':
        row=verify_walk_row(q,i,offset,res,m);raw=_raw_from_sample(row)
    elif route=='rocketbox':
        row=wave.validate_row(q,i,offset,res,m);raw=wave_raw(row)
    elif route=='rocketbox_sit':
        row=sit.verify_row(q,i,offset,res,m);raw=_raw_from_sample(row)
    else:raise ValueError('Unreviewed contextual visual route')
    if raw!=tick:raise ValueError('Actual native contextual raster pose differs from its original state tick')
    return row

def audit_sample(route,q,n,i,offset,row,m,tick):
    if route=='rocketbox_walk':
        r=verify_compact_walk_row(q,i,offset,row,m);raw=_raw_from_sample(r)
    elif route=='rocketbox':
        r=wave.validate_compact_row(q,i,offset,row,m);raw=wave_raw(r)
    elif route=='rocketbox_sit':
        r=sit.verify_compact(q,i,offset,row,m);raw=_raw_from_sample(r)
    else:raise ValueError('Unreviewed contextual visual route')
    if raw!=tick:raise ValueError('Persisted native contextual sample differs from actual state tick')


def check_visibility(value,n,m):
    """Actual low-resolution native depth-mask QA; not a video raster."""
    if not isinstance(value,dict) or value.get('world')!=m.get('world') or value.get('actor')!=m.get('actor') or type(value.get('frame')) is not int or value['frame']!=n:
        raise ValueError('Sampled depth visibility belongs to another actor/world/frame: '+str(value))
    a=value.get('actorPixels');v=value.get('visiblePixels');r=value.get('ratio')
    if type(a) is not int or type(v) is not int or not 200<=a<=96*170 or not 0<=v<=min(96*170,a+3) or type(r) not in (int,float) or not math.isfinite(r) or not .90<=r<=1 or abs(r-min(1,v/a))>1e-8:
        raise ValueError('Sampled depth visibility failed (requires actorPixels >=200 and ratio >=0.90): '+str(value))
    return {'world':value['world'],'frame':n,'actor':value['actor'],
            'actorPixels':a,'visiblePixels':v,'ratio':r}

def collect_world(page,w,folder,errors,raster=True):
    route=w['route'];state_api=ADAPTERS[route][1]
    ticks=[];samples=[];meta=None;by_frame={s['frame']-w['start']:s for s in w['samples']}
    for seg in w['segments']:
        q=seg['q'];start=seg['offset'];end=start+q['frames']
        m=check_meta(route,q,page.evaluate('q=>window.setup(q)',q))
        if meta is not None and m!=meta:raise ValueError('Native contextual world changed across caption seam')
        meta=m;cursor=start
        if len(ticks)!=start:raise ValueError('Skipped original contextual tick')
        def advance(hi):
            nonlocal cursor
            if hi==cursor:return
            batch=page.evaluate('([api,lo,hi])=>{const rows=[];for(let n=lo;n<hi;n++) rows.push(window[api](n));return rows;}',[state_api,cursor,hi])
            if not isinstance(batch,list) or len(batch)!=hi-cursor:raise ValueError('Missing native contextual ticks')
            for row in batch:ticks.append(check_tick(route,q,row,len(ticks),meta,ticks[-1] if ticks else None))
            cursor=hi
        for n in sorted(n for n in by_frame if start<=n<end):
            advance(n+1)
            if not raster:continue
            s=by_frame[n];same_seg,_,i=sample_location(w,s)
            if same_seg!=seg:raise ValueError('Wrong native contextual sample segment')
            res=page.evaluate('([q,i,off])=>window.drawFrame(q,i,off)',[q,i,start])
            row=check_sample(route,q,n,i,start,res,meta,ticks[n])
            measured=None
            try:
                measured=page.evaluate('window.measureRocketboxVisibility()')
                visibility=check_visibility(measured,n,meta)
            except Exception as error:
                _save_json(folder,'visibility_failure.json',{'sample':s,'route':route,'measured':measured,
                    'error':str(error),'required_actor_pixels':200,'required_ratio':.90})
                raise
            data=base64.b64decode(res['jpeg'],validate=True);h=verify_jpeg(data);name=frame_name(s)
            (folder/name).write_bytes(data)
            samples.append({'sample':s,'file':name,'byte_count':len(data),'sha256':h,'native_row':row,'visibility':visibility})
            if errors:raise ValueError('Native browser error: '+str(errors[:3]))
            print(f'Native contextual raster {name}, {route}, original native tick {n}',flush=True)
        advance(end)
    if len(ticks)!=w['count'] or errors or raster and len(samples)!=len(w['samples']):
        raise ValueError('Incomplete native contextual world')
    extra=walk_audit(page.evaluate('window.rocketboxWalkAudit()'),ticks[-1],meta) if route=='rocketbox_walk' else None
    print(f'Contextual world {route}: {len(ticks)} original-clock state calls, {len(samples)} raster calls',flush=True)
    return {'digest':w['digest'],'route':route,'start':w['start'],'count':w['count'],
            'meta':meta,'walk_audit':extra,'rows':ticks},samples

def collect(page,origin,b,folder,errors,raster=True):
    complete=[];rows=[]
    for w in worlds(b['plan.json'],b['lab_plan_manifest.json'],b['schedule.json']):
        page.goto(origin+ADAPTERS[w['route']][0],wait_until='domcontentloaded')
        page.wait_for_function('window.ready===true',timeout=360000)
        a,s=collect_world(page,w,folder,errors,raster);complete.append(a);rows.extend(s)
    cast=actors_same([x['meta'] for x in complete])
    # Compact text retains every native numeric value and keeps the bounded
    # artifact well below the size ceiling across browser platforms.
    tb=json.dumps(complete,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
    if len(tb)>MAX_JSON_BYTES:raise ValueError('Native contextual tick artifact exceeds bounded size')
    (folder/'native_context_ticks.json').write_bytes(tb)
    common={'version':VERSION,'plan_id':b['lab_plan_manifest.json']['plan_id'],'source_script_sha256':_digest(SCRIPT.encode()),
           'fps':30,'size':list(SIZE),'full_frames':FULL_FRAMES,'native_tick_count':sum(x['count'] for x in complete),
           'native_tick_sha256':_digest(tb),'source_actor':cast,'separate_action_world_clocks':True,
           'cross_action_continuous_pose_proven':False,'concatenated_video':False,'all_frames_rasterized':False}
    if not raster:
        result={**common,'status':'actual_contextual_non_raster_ticks_only','world_counts':[x['count'] for x in complete],
                'world_routes':[x['route'] for x in complete],'actual_raster_calls':0}
        _save_json(folder,'ticks_only_receipt.json',result)
        return result
    report={**common,'status':'native_contextual_samples_rendered','sample_count':BUDGET,'native_depth_visibility_probed':True,'samples':rows}
    _save_json(folder,'native_context_samples.json',report)
    return report

def render(plan_folder,folder,raster=True):
    from playwright.sync_api import sync_playwright
    b=read_bundle(plan_folder);_new_dir(folder)
    for name,v in b.items():_save_json(folder,name,v)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    origin=f'http://127.0.0.1:{server.server_address[1]}/';errors=[]
    try:
        with sync_playwright() as pw:
            kwargs=dict(headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
            if os.getenv('CHROMIUM_PATH'):kwargs['executable_path']=os.environ['CHROMIUM_PATH']
            browser=pw.chromium.launch(**kwargs)
            try:
                page=browser.new_page(viewport={'width':SIZE[0],'height':SIZE[1]},device_scale_factor=1)
                page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((origin,'blob:','data:')) else r.abort())
                page.on('pageerror',lambda error:errors.append(str(error)))
                page.on('console',lambda message:errors.append(message.text) if message.type=='error' else None)
                result=collect(page,origin,b,folder,errors,raster)
            finally:browser.close()
    finally:
        server.shutdown();server.server_close();thread.join(timeout=5)
    return audit(folder) if raster else result

def audit(folder):
    b=read_bundle(folder);s=b['schedule.json']['samples'];ww=worlds(b['plan.json'],b['lab_plan_manifest.json'],b['schedule.json'])
    if {x.name for x in folder.iterdir()}!=set(PLAN_FILES+REPORT_FILES+tuple(map(frame_name,s))):
        raise ValueError('Unexpected or incomplete contextual native proof artifacts')
    report=_read_json(folder,'native_context_samples.json')
    expected={'version':VERSION,'status':'native_contextual_samples_rendered','plan_id':b['lab_plan_manifest.json']['plan_id'],
              'source_script_sha256':_digest(SCRIPT.encode()),'fps':30,'size':list(SIZE),'full_frames':FULL_FRAMES,
              'native_tick_count':FULL_FRAMES,'sample_count':BUDGET,'native_depth_visibility_probed':True,'separate_action_world_clocks':True,
              'cross_action_continuous_pose_proven':False,'concatenated_video':False,'all_frames_rasterized':False}
    if any(type(report.get(k)) is not type(v) or report.get(k)!=v for k,v in expected.items()):
        raise ValueError('Wrong native contextual receipt/clock')
    stored=_read_file(folder,'native_context_ticks.json',MAX_JSON_BYTES)
    if _digest(stored)!=report.get('native_tick_sha256'):raise ValueError('Changed actual contextual state artifact')
    ticks=json.loads(stored);rows=report.get('samples')
    if not isinstance(ticks,list) or len(ticks)!=len(ww) or not isinstance(rows,list) or len(rows)!=BUDGET:
        raise ValueError('Wrong contextual source world or raster count')
    cast=actors_same([x['meta'] for x in ticks])
    if cast!=report.get('source_actor'):raise ValueError('Changed actual contextual identity ledger')
    seen=set();details=[];visibility_all=[];j=0
    for w,v in zip(ww,ticks):
        for k in ('digest','route','start','count'):
            if v.get(k)!=w[k]:raise ValueError('Changed contextual world or original clock')
        route=w['route'];m=v.get('meta');tt=v.get('rows')
        if not isinstance(tt,list) or len(tt)!=w['count']:raise ValueError('Missing actual contextual native state ticks')
        for seg in w['segments']:check_meta(route,seg['q'],m)
        for n,row in enumerate(tt):check_tick(route,shot_for(w,n)['q'],row,n,m,tt[n-1] if n else None)
        poses=set();world_visibility=[]
        for sample in w['samples']:
            r=rows[j];j+=1
            if r.get('sample')!=sample or r.get('file')!=frame_name(sample):raise ValueError('Changed contextual sample ID')
            data=_read_file(folder,r['file'],MAX_JPEG_BYTES);h=verify_jpeg(data)
            if h!=r.get('sha256') or len(data)!=r.get('byte_count') or h in seen:raise ValueError('Changed/duplicate contextual raster')
            seen.add(h);seg,n,i=sample_location(w,sample);nr=r['native_row']
            audit_sample(route,seg['q'],n,i,seg['offset'],nr,m,tt[n]);poses.add(nr['pose'])
            vis=check_visibility(r.get('visibility'),n,m);world_visibility.append(vis);visibility_all.append(vis)
        if len(poses)<2:raise ValueError('Contextual authored action sampled pose did not change')
        if route=='rocketbox_walk':walk_audit(v.get('walk_audit'),tt[-1],m)
        elif v.get('walk_audit') is not None:raise ValueError('Unexpected walk audit on separate action')
        details.append({'route':route,'world':m['world'],'native_ticks':len(tt),'actual_samples':len(w['samples']),
                        'sampled_poses':len(poses),'world_digest':w['digest'],
                        'min_visibility_ratio':min(x['ratio'] for x in world_visibility),
                        'min_actor_pixels':min(x['actorPixels'] for x in world_visibility)})
    return {'status':'native_contextual_original_clock_samples_audited','version':VERSION,'plan_id':expected['plan_id'],
            'source_actor':cast,'full_frames':FULL_FRAMES,'actual_samples':BUDGET,'sample_frames':[x['frame'] for x in s],
            'native_tick_count':FULL_FRAMES,'native_tick_sha256':_digest(stored),'actual_raster_sha256':sorted(seen),
            'worlds':details,'native_depth_visibility_probed':True,
            'min_visibility_ratio':min(x['ratio'] for x in visibility_all),'min_actor_pixels':min(x['actorPixels'] for x in visibility_all),
            'separate_action_world_clocks':True,'cross_action_continuous_pose_proven':False,
            'full_video_rendered':False,'scope':'fixed synthetic context same authored source; 12 native raster samples plus all original state calls, not cross-action root/pose continuity or general physics'}


def audit_ticks_only(folder):
    """Independent no-raster replay receipt verifier, never a raster proof."""
    b=read_bundle(folder);ww=worlds(b['plan.json'],b['lab_plan_manifest.json'],b['schedule.json'])
    if {x.name for x in folder.iterdir()}!=set(PLAN_FILES+('native_context_ticks.json','ticks_only_receipt.json')):
        raise ValueError('Unexpected or incomplete contextual tick-only artifacts')
    report=_read_json(folder,'ticks_only_receipt.json')
    expected={'version':VERSION,'status':'actual_contextual_non_raster_ticks_only',
              'plan_id':b['lab_plan_manifest.json']['plan_id'],'source_script_sha256':_digest(SCRIPT.encode()),
              'fps':30,'size':list(SIZE),'full_frames':FULL_FRAMES,'native_tick_count':FULL_FRAMES,
              'world_counts':list(EXPECTED_WORLD_COUNTS),'world_routes':['rocketbox_walk','rocketbox','rocketbox_sit'],
              'actual_raster_calls':0,'separate_action_world_clocks':True,
              'cross_action_continuous_pose_proven':False,'concatenated_video':False,'all_frames_rasterized':False}
    if any(type(report.get(k)) is not type(v) or report.get(k)!=v for k,v in expected.items()):
        raise ValueError('Wrong native contextual tick-only receipt/clock')
    stored=_read_file(folder,'native_context_ticks.json',MAX_JSON_BYTES)
    if _digest(stored)!=report.get('native_tick_sha256'):raise ValueError('Changed contextual tick-only evidence hash')
    ticks=json.loads(stored)
    if not isinstance(ticks,list) or len(ticks)!=len(ww):raise ValueError('Wrong contextual tick-only world count')
    cast=actors_same([x['meta'] for x in ticks])
    if cast!=report.get('source_actor'):raise ValueError('Changed actual contextual tick-only actor ledger')
    for w,v in zip(ww,ticks):
        for k in ('digest','route','start','count'):
            if v.get(k)!=w[k]:raise ValueError('Wrong contextual tick-only world identity')
        route=w['route'];m=v.get('meta');tt=v.get('rows')
        if not isinstance(tt,list) or len(tt)!=w['count']:raise ValueError('Missing contextual tick-only rows')
        for seg in w['segments']:check_meta(route,seg['q'],m)
        for n,row in enumerate(tt):check_tick(route,shot_for(w,n)['q'],row,n,m,tt[n-1] if n else None)
        if route=='rocketbox_walk':walk_audit(v.get('walk_audit'),tt[-1],m)
        elif v.get('walk_audit') is not None:raise ValueError('Unexpected walk audit on separate world')
    return {**expected,'status':'actual_contextual_ticks_independently_audited','source_actor':cast,
            'native_tick_sha256':_digest(stored),'scope':'actual authored source contact/pose state only; no new visual rasters or cross-action pose continuity'}

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='command',required=True)
    i=s.add_parser('plan');i.add_argument('output',type=Path)
    for action in ('render','ticks-only'):
        r=s.add_parser(action);r.add_argument('plan_dir',type=Path);r.add_argument('output',type=Path)
    for action in ('audit','audit-ticks'):
        a=s.add_parser(action);a.add_argument('proof_dir',type=Path);a.add_argument('receipt',type=Path)
    args=p.parse_args()
    if args.command=='plan':print(json.dumps(create_plan(args.output)['schedule.json'],indent=2))
    elif args.command in ('render','ticks-only'):print(json.dumps(render(args.plan_dir,args.output,raster=args.command=='render'),indent=2))
    else:
        result=(audit(args.proof_dir) if args.command=='audit' else audit_ticks_only(args.proof_dir));args.receipt.parent.mkdir(parents=True,exist_ok=True)
        with args.receipt.open('xb') as f:f.write(_json_bytes(result))
        print(json.dumps(result,indent=2))
if __name__=='__main__':main()
