"""Frame-accurate lab shard planning; identity and original per-shot clock preserved."""
from hashlib import sha256
import json,math
from pathlib import Path
from schwarzschild_contract import verify_meta as bh_meta,verify_row as bh_row
from shot_camera_contract import verify_camera
from scenic_mist_contract import verify_scenic_mist
from far_fir_contract import verify_far_fir
from woodland_dressing_contract import verify_woodland_dressing
from fort_contract import verify_fort,verify_frame as fort_frame
from historic_library_contract import verify_library,replay_frame as library_frame
from alpine_contract import verify_alpine,verify_frame as alpine_frame
from tropical_contract import verify_tropical,verify_frame as tropical_frame
from rocketbox_contract import validate_meta as rb_meta, validate_compact_row as rb_row, validate_story_identity
from rocketbox_walk_contract import verify_walk_meta as rbw_meta,verify_compact_walk_row as rbw_row,verify_walk_step as rbw_step,verify_audit as rbw_audit
from rocketbox_seat_contract import verify_meta as rbs_meta,verify_compact as rbs_row,verify_step as rbs_step
from rocketbox_sit_contract import verify_meta as rbsi_meta,verify_compact as rbsi_row,verify_step as rbsi_step
from rocketbox_pickup_contract import verify_meta as rbp_meta,verify_compact as rbp_row,verify_step as rbp_step
from distant_stand_contract import verify_stands
from mountain_rail_contract import verify_rail,rail_row,rail_step
from road_vehicle_contract import verify_meta as vehicle_meta,validate_row as vehicle_row,digest as vehicle_digest
from waterfall_contract import verify_meta as waterfall_meta,verify_row as waterfall_row
from rail_contract import verify_meta as steam_meta,validate_frame as steam_row,validate_step as steam_step
from turboprop_contract import verify_meta as aircraft_meta,validate_frame as aircraft_row,verify_step as aircraft_step
from city_bus_contract import verify_meta as city_bus_meta,validate_frame as city_bus_row,verify_step as city_bus_step
from ferry_route_contract import verify_meta as ferry_meta,validate_frame as ferry_row,verify_step as ferry_step
from yacht_contract import verify_meta as yacht_meta,validate_frame as yacht_row,verify_step as yacht_step
from orbital_visual_contract import verify_meta as orbital_meta,validate_frame as orbital_row,verify_step as orbital_step
from bicycle_contract import verify_meta as bike_meta,validate_frame as bike_row,verify_step as bike_step
from carriage_contract import verify_meta as carriage_meta,validate_frame as carriage_row,verify_step as carriage_step
from articulated_truck_contract import verify_meta as hauler_meta,validate_frame as hauler_row,verify_step as hauler_step
from ocean_contract import verify_meta as ocean_meta,verify_row as ocean_row
from market_cloth_contract import verify_meta as market_meta,verify_pose as market_pose,step as market_step
from windmill_contract import verify_meta as windmill_meta,verify_state as windmill_pose,step as windmill_step
from autumn_contract import verify_meta as autumn_meta,verify_state as autumn_pose,step as autumn_step
from rain_contract import verify_meta as rain_meta,verify_state as rain_pose,step as rain_step
from rbc_contract import verify_meta as rbc_meta,verify_state as rbc_pose,step as rbc_step,verify_boundary as rbc_boundary
from volcano_contract import verify_meta as volcano_meta,verify_state as volcano_pose,step as volcano_step
from medaka_contract import verify_meta as medaka_meta,verify_state as medaka_pose,step as medaka_step,verify_camera_position as medaka_camera
def plan_id(plan):
    return sha256(json.dumps(plan,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def ranges(plan,limit=150):
    if not isinstance(limit,int) or limit<1:raise ValueError('positive limit required')
    total=sum(q['frames'] for q in plan)
    if not plan or total>9000 or any(not isinstance(q.get('frames'),int) or q['frames']<1 for q in plan):raise ValueError('invalid lab plan')
    return [{'index':i,'start':s,'end':min(total,s+limit),'plan_id':plan_id(plan)} for i,s in enumerate(range(0,total,limit))]
def segments(plan,start,end,key_fn):
    total=sum(q['frames'] for q in plan)
    if not isinstance(start,int) or not isinstance(end,int) or not 0<=start<end<=total:raise ValueError('bad frame range')
    offsets={};global_start=0
    for index,q in enumerate(plan):
        n=q['frames'];key=key_fn(q);offset=offsets.get(key,0)
        lo=max(start-global_start,0);hi=min(end-global_start,n)
        if lo<hi:
            yield {'shot':index,'q':q,'start':lo,'end':hi,'offset':offset,'global_start':global_start+lo,'global_end':global_start+hi}
        offsets[key]=offset+n
        global_start+=n
def validate_manifests(plan,manifests):
    target=plan_id(plan);total=sum(q['frames'] for q in plan);next_frame=0
    ordered=sorted(manifests,key=lambda m:m['start']);cast_hashes={};crowd_hashes={};stationary_groups={};camera_groups={};vehicle_groups={};ocean_groups={};waterfall_groups={};steam_groups={};aircraft_groups={};city_bus_groups={};ferry_groups={};yacht_groups={};orbital_groups={};bike_groups={};carriage_groups={};hauler_groups={};market_groups={};windmill_groups={};autumn_groups={};rain_groups={};rbc_groups={};volcano_groups={};medaka_groups={};rocketbox_groups={};rocketbox_walk_groups={};rocketbox_seat_groups={};rocketbox_sit_groups={};rocketbox_pickup_groups={};blackhole_groups={};stand_hashes={};rail_shots={};mist_counts={};fir_signatures={};woodland_signatures={};fort_signatures={};library_signatures={};alpine_signatures={};tropical_signatures={};vehicle_sha=None;mode=None
    if not ordered:raise ValueError('No shard manifests')
    validate_story_identity(plan)
    for m in ordered:
        if m.get('plan_id')!=target or m.get('start')!=next_frame or m.get('end',0)<=next_frame or m.get('end')>total or m.get('frames')!=m['end']-m['start'] or m.get('size')!=[1080,1920] or m.get('fps')!=30 or m.get('status')!='shard_rendered_lab':
            raise ValueError('Missing, duplicate, mismatched or invalid shard')
        # All mixed/grounded shards must preserve the exact roster digest and
        # report the real route for every timeline-covered shot.
        backend=m.get('backend','procedural')
        if mode is None:
            mode=backend
            if any(q.get('stationary_track') is not None for q in plan):
                from scene_route import validate_plan_routes
                validate_plan_routes(plan,backend)
        if mode!=backend:raise ValueError('Shard backend mismatch')
        if backend in ('mixed','grounded','interior','planet','crowd','city','dune','historical','stationary','road_vehicle','ocean','waterfall','steam_rail','civilian_aircraft','city_bus','civilian_ferry','sailing_yacht','orbital_visual','bicycle','horse_cart','articulated_truck','market_cloth','rocketbox','rocketbox_walk','rocketbox_seat','rocketbox_sit','rocketbox_pickup','schwarzschild','windmill','historical_fort','historical_library','autumn','rain_path','alpine_snow','tropical_valley','rbc','volcano','medaka') or any(q.get('scenic_mist') or q.get('far_fir') or q.get('woodland_dressing') for q in plan):
            from scene_route import resolve_route, route_world_key, crowd_world_id
            reports=m.get('shots',[])
            key=route_world_key
            expected=list(segments(plan,m['start'],m['end'],key))
            if len(reports)!=len(expected):raise ValueError('Missing per-shot evidence')
            for r,seg in zip(reports,expected):
                q=seg['q'];route=resolve_route(q,backend)
                if r.get('shot')!=seg['shot'] or r.get('global_start')!=seg['global_start'] or r.get('global_end')!=seg['global_end'] or r.get('route')!=route or r.get('world_offset')!=seg['offset'] or r.get('world_frame_start')!=seg['offset']+seg['start'] or r.get('world_frame_end')!=seg['offset']+seg['end']:
                    raise ValueError('Shard shot route/range mismatch')
                if q.get('textured_lead') and (r.get('wardrobeMode')!='textured_full_v1' or r.get('modelDetail')!='high' or r.get('outfit') not in ('male_casualsuit01','male_casualsuit03','male_casualsuit05')):raise ValueError('Missing planned textured actor proof')
                verify_scenic_mist(q,r)
                woodland_sig=verify_woodland_dressing(q,r)
                if woodland_sig is not None and woodland_signatures.setdefault(route_world_key(q),woodland_sig)!=woodland_sig:raise ValueError('Woodland scan placement changed across shards')
                fir_sig=verify_far_fir(q,r)
                if fir_sig is not None and fir_signatures.setdefault(route_world_key(q),fir_sig)!=fir_sig:raise ValueError('Distant textured fir changed across shards')
                if q.get('scenic_mist'):
                    mist_key=route_world_key(q);material_count=r['mist']['materials']
                    if mist_counts.setdefault(mist_key,material_count)!=material_count:raise ValueError('Scenic mist material count changed across shards')
                if q.get('scenic_forest'):
                    if r.get('scenic_forest')!=q['scenic_forest'] or r.get('landscape_camera')!=q['landscape_camera']:raise ValueError('Missing scenic rail versions')
                    sig=verify_rail(q,r.get('rail'),r.get('scenic'));rows=r.get('rail_rows')
                    if not isinstance(rows,list) or len(rows)!=seg['end']-seg['start']:raise ValueError('Missing actual scenic rail frame rows')
                    record=rail_shots.setdefault(seg['shot'],{'sig':sig,'last':None})
                    if record['sig']!=sig:raise ValueError('Scenic camera path changed across shards')
                    for row,i in zip(rows,range(seg['start'],seg['end'])):
                        rail_row(row,i)
                        if record['last'] is not None:rail_step(record['last'],row)
                        record['last']=row
                if q.get('distant_stands'):
                    if r.get('distant_stands')!=q['distant_stands']:raise ValueError('Missing distant stand version')
                    signature=verify_stands(r.get('stands'));stand_key=route_world_key(q)
                    if stand_hashes.setdefault(stand_key,signature)!=signature:raise ValueError('Distant stand layout changed across shards')
                if q.get('distant_relief'):
                    ev=r.get('relief',{});
                    if r.get('distant_relief')!=q['distant_relief'] or ev.get('reliefGrid')!=[145,141] or ev.get('reliefCell')!=4 or ev.get('reliefIterations')!=12 or not isinstance(ev.get('reliefMassError'),(int,float)) or not 0<=ev['reliefMassError']<=.001 or not isinstance(ev.get('reliefMoved'),(int,float)) or ev['reliefMoved']<=0 or not isinstance(ev.get('reliefPeakDelta'),(int,float)) or ev['reliefPeakDelta']<=0:raise ValueError('Invalid distant relief report')
                if route=='schwarzschild':
                    sig=bh_meta(q,r.get('blackhole_meta',{}))
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('blackhole_rows')
                    if r.get('actor') is not None or r.get('illustration') is not True or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing Schwarzschild ray proof')
                    g=blackhole_groups.setdefault(route_world_key(q),{'sig':sig,'last':None,'end':0})
                    if g['sig']!=sig or g['end']!=begin:raise ValueError('Schwarzschild clock/source changed')
                    prev=r.get('blackhole_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last'])):raise ValueError('Black hole camera discontinuity across shards')
                    for row,n in zip(rows,range(begin,end)):g['last']=bh_row(q,n,row)
                    g['end']=end
                elif route=='rocketbox_pickup':
                    meta=rbp_meta(q,r.get('rocketbox_pickup_meta',{}));actor=q['actor_profile']['id'];digest=meta['modelSha256']
                    if r.get('actor')!=actor or r.get('modelSha256')!=digest or cast_hashes.setdefault(actor,digest)!=digest:raise ValueError('Changed carton pickup actor shard identity')
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('rocketbox_pickup_rows')
                    if not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing exact carton pickup evidence')
                    g=rocketbox_pickup_groups.setdefault(route_world_key(q),{'last':None,'end':0,'meta':meta})
                    if g['meta']!=meta or g['end']!=begin:raise ValueError('Changed table world/clock')
                    prev=r.get('rocketbox_pickup_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Pickup rig discontinuity across shards')
                    for row,i in zip(rows,range(seg['start'],seg['end'])):
                        rbp_row(q,i,seg['offset'],row,meta)
                        if g['last'] is not None:rbp_step(g['last'],row)
                        g['last']=row
                    g['end']=end
                elif route=='rocketbox_sit':
                    meta=rbsi_meta(q,r.get('rocketbox_sit_meta',{}));actor=q['actor_profile']['id'];digest=meta['modelSha256']
                    if r.get('actor')!=actor or r.get('modelSha256')!=digest or cast_hashes.setdefault(actor,digest)!=digest:raise ValueError('Changed sitting actor shard identity')
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('rocketbox_sit_rows')
                    if not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing exact sit transition evidence')
                    g=rocketbox_sit_groups.setdefault(route_world_key(q),{'last':None,'end':0,'meta':meta})
                    if g['meta']!=meta or g['end']!=begin:raise ValueError('Changed calibrated seat world/clock')
                    prev=r.get('rocketbox_sit_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Sit rig discontinuity across shards')
                    for row,i in zip(rows,range(seg['start'],seg['end'])):
                        rbsi_row(q,i,seg['offset'],row,meta)
                        if g['last'] is not None:rbsi_step(g['last'],row)
                        g['last']=row
                    g['end']=end
                elif route=='rocketbox_seat':
                    meta=rbs_meta(q,r.get('rocketbox_seat_meta',{}));actor=q['actor_profile']['id'];digest=meta['modelSha256']
                    if r.get('actor')!=actor or r.get('modelSha256')!=digest or cast_hashes.setdefault(actor,digest)!=digest:raise ValueError('Changed seated actor shard identity')
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('rocketbox_seat_rows')
                    if not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing exact seated frame evidence')
                    g=rocketbox_seat_groups.setdefault(route_world_key(q),{'last':None,'end':0,'meta':meta})
                    if g['meta']!=meta or g['end']!=begin:raise ValueError('Changed calibrated chair world/clock')
                    prev=r.get('rocketbox_seat_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Seated rig discontinuity across shards')
                    for row,i in zip(rows,range(seg['start'],seg['end'])):
                        rbs_row(q,i,seg['offset'],row,meta)
                        if g['last'] is not None:rbs_step(g['last'],row)
                        g['last']=row
                    g['end']=end
                elif route=='rocketbox_walk':
                    meta=rbw_meta(q,r.get('rocketbox_walk_meta',{}));actor=q['actor_profile']['id'];digest=meta['modelSha256']
                    if r.get('actor')!=actor or r.get('modelSha256')!=digest or cast_hashes.setdefault(actor,digest)!=digest:raise ValueError('Changed Rocketbox walking shard identity')
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('rocketbox_walk_rows')
                    if not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing native walking frame evidence')
                    g=rocketbox_walk_groups.setdefault(route_world_key(q),{'last':None,'end':0,'meta':meta})
                    if g['meta']!=meta or g['end']!=begin:raise ValueError('Changed walk world/clock')
                    prev=r.get('rocketbox_walk_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Walking rig discontinuity across shards')
                    for row,i in zip(rows,range(seg['start'],seg['end'])):
                        rbw_row(q,i,seg['offset'],row,meta)
                        if g['last'] is not None:rbw_step(g['last'],row)
                        g['last']=row
                    rbw_audit(r.get('rocketbox_walk_audit',{}),rows[-1],meta)
                    g['end']=end
                elif route=='rocketbox':
                    meta=rb_meta(q,r.get('rocketbox_meta',{}));actor=q['actor_profile']['id'];digest=meta['modelSha256']
                    if r.get('actor')!=actor or r.get('modelSha256')!=digest or cast_hashes.setdefault(actor,digest)!=digest:raise ValueError('Rocketbox shard actor changed')
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('rocketbox_rows')
                    if not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing gesture per-frame evidence')
                    g=rocketbox_groups.setdefault(route_world_key(q),{'last':None,'end':0,'meta':meta})
                    if g['meta']!=meta or g['end']!=begin:raise ValueError('Changed gesture group clock or source')
                    prev=r.get('rocketbox_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Gesture rig discontinuity across shards')
                    for row,i in zip(rows,range(seg['start'],seg['end'])):
                        rb_row(q,i,seg['offset'],row,meta);g['last']=row
                    g['end']=end
                elif route=='tropical_valley':
                    signature=verify_tropical(q,r.get('tropical_meta',{}));k=route_world_key(q)
                    if tropical_signatures.setdefault(k,signature)!=signature or r.get('actor') is not None or r.get('fictional') is not True:raise ValueError('Tropical world changed across shards')
                    rows=r.get('tropical_rows',[])
                    if len(rows)!=seg['end']-seg['start']:raise ValueError('Missing tropical camera rows')
                    for i,row in zip(range(seg['start'],seg['end']),rows):tropical_frame(q,i,dict(actor=None,tropicalVersion=q['tropical_version'],tropicalSeed=q['layout'],tropicalFrame=row['frame'],tropicalCamera=row['camera'],triangles=row['triangles']))
                elif route=='alpine_snow':
                    signature=verify_alpine(q,r.get('alpine_meta',{}));k=route_world_key(q)
                    if alpine_signatures.setdefault(k,signature)!=signature or r.get('actor') is not None or r.get('fictional') is not True:raise ValueError('Alpine terrain changed across shards')
                    rows=r.get('alpine_rows',[])
                    if len(rows)!=seg['end']-seg['start']:raise ValueError('Missing alpine camera rows')
                    for i,row in zip(range(seg['start'],seg['end']),rows):alpine_frame(q,i,dict(actor=None,alpineVersion=q['alpine_version'],alpineSeed=q['layout'],alpineFrame=row['frame'],alpineCamera=row['camera'],triangles=row['triangles']))
                elif route=='historical_library':
                    signature=verify_library(q,r.get('library_meta',{}));k=route_world_key(q)
                    if library_signatures.setdefault(k,signature)!=signature or r.get('actor') is not None or r.get('fictional') is not True:raise ValueError('Historic library layout changed across shards')
                    rows=r.get('library_rows',[])
                    if len(rows)!=seg['end']-seg['start']:raise ValueError('Missing library camera rows')
                    for i,row in zip(range(seg['start'],seg['end']),rows):library_frame(q,i,row)
                elif route=='historical_fort':
                    signature=verify_fort(q,r.get('fort_meta',{}));k=route_world_key(q)
                    if fort_signatures.setdefault(k,signature)!=signature or r.get('actor') is not None or r.get('fictional') is not True:raise ValueError('Fort layout changed across shards')
                    rows=r.get('fort_rows',[])
                    if len(rows)!=seg['end']-seg['start']:raise ValueError('Missing fort camera rows')
                    for i,row in zip(range(seg['start'],seg['end']),rows):fort_frame(q,i,dict(fort_version=q['fort_version'],fort_seed=q['layout'],actor=None,triangles=30000,fort_frame=row[0],view=row[1:]))
                elif route=='medaka':
                    meta=r.get('medaka_meta',{});medaka_meta(q,meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('medaka_rows')
                    if r.get('actor') is not None or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing native medaka actual skinned geometry evidence')
                    signature=json.dumps(meta,sort_keys=True,separators=(',',':'))
                    g=medaka_groups.setdefault(route_world_key(q),{'sig':signature,'last':None})
                    if g['sig']!=signature:raise ValueError('Medaka source habitat or asset changed across shards')
                    prev=r.get('medaka_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Medaka skin/path pose discontinuity')
                    if r.get('first_position')!=rows[0].get('pos') or r.get('last_position')!=rows[-1].get('pos'):raise ValueError('Medaka camera report differs from actual frame rows')
                    for row,f in zip(rows,range(begin,end)):
                        medaka_pose(q,f,row)
                        medaka_camera(q,row)
                        if g['last'] is not None:medaka_step(g['last'],row)
                        g['last']=row
                elif route=='volcano':
                    meta=r.get('volcano_meta',{});volcano_meta(q,meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('volcano_rows')
                    if r.get('actor') is not None or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing native volcano lava and plume evidence')
                    signature=json.dumps(meta,sort_keys=True,separators=(',',':'))
                    g=volcano_groups.setdefault(route_world_key(q),{'sig':signature,'last':None})
                    if g['sig']!=signature:raise ValueError('Volcano source terrain or textures changed across shards')
                    prev=r.get('volcano_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Volcano lava/ash pose discontinuity')
                    for row,f in zip(rows,range(begin,end)):
                        volcano_pose(q,f,row)
                        if g['last'] is not None:volcano_step(g['last'],row)
                        g['last']=row
                elif route=='rbc':
                    meta=r.get('rbc_meta',{});rbc_meta(q,meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('rbc_rows')
                    if r.get('actor') is not None or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing native RBC cell and fluid evidence')
                    signature=json.dumps(meta,sort_keys=True,separators=(',',':'))
                    g=rbc_groups.setdefault(route_world_key(q),{'sig':signature,'last':None})
                    if g['sig']!=signature:raise ValueError('RBC source geometry changed across shards')
                    prev=r.get('rbc_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=rbc_boundary(q,g['last']['n'],g['last']))):raise ValueError('RBC cell/tracer pose continuity failed')
                    for row,f in zip(rows,range(begin,end)):
                        rbc_pose(q,f,row)
                        if g['last'] is not None:rbc_step(g['last'],row)
                        g['last']=row
                elif route=='rain_path':
                    meta=r.get('rain_meta',{});rain_meta(q,meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('rain_rows')
                    if r.get('actor') is not None or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing native rain contact evidence')
                    signature=json.dumps(meta,sort_keys=True,separators=(',',':'))
                    g=rain_groups.setdefault(route_world_key(q),{'sig':signature,'last':None})
                    if g['sig']!=signature:raise ValueError('Rain geometry or asset changed across shards')
                    prev=r.get('rain_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Rain pose continuity failed')
                    for row,f in zip(rows,range(begin,end)):
                        rain_pose(q,f,row)
                        if g['last'] is not None:rain_step(g['last'],row)
                        g['last']=row
                elif route=='autumn':
                    meta=r.get('autumn_meta',{});autumn_meta(q,meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('autumn_rows')
                    if r.get('actor') is not None or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing native autumn leaf evidence')
                    signature=json.dumps(meta,sort_keys=True,separators=(',',':'))
                    g=autumn_groups.setdefault(route_world_key(q),{'sig':signature,'last':None})
                    if g['sig']!=signature:raise ValueError('Autumn geometry or asset changed across shards')
                    prev=r.get('autumn_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Autumn leaf continuity failed')
                    for row,f in zip(rows,range(begin,end)):
                        autumn_pose(q,f,row)
                        if g['last'] is not None:autumn_step(g['last'],row)
                        g['last']=row
                elif route=='windmill':
                    meta=r.get('windmill_meta',{});windmill_meta(q,meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('windmill_rows')
                    if r.get('actor') is not None or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing native windmill rotor evidence')
                    signature=json.dumps(meta,sort_keys=True,separators=(',',':'))
                    g=windmill_groups.setdefault(route_world_key(q),{'sig':signature,'last':None})
                    if g['sig']!=signature:raise ValueError('Windmill geometry or asset changed across shards')
                    prev=r.get('windmill_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Windmill rotor discontinuity across shards')
                    for row,f in zip(rows,range(begin,end)):
                        windmill_pose(q,f,row)
                        if g['last'] is not None:windmill_step(g['last'],row)
                        g['last']=row
                elif route=='market_cloth':
                    meta=r.get('market_meta',{});market_meta(q,meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('market_rows')
                    if r.get('actor') is not None or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing native market cloth evidence')
                    signature=json.dumps(meta,sort_keys=True,separators=(',',':'))
                    g=market_groups.setdefault(route_world_key(q),{'sig':signature,'last':None})
                    if g['sig']!=signature:raise ValueError('Market geometry or role changed across shards')
                    prev=r.get('market_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Cloth discontinuity across shards')
                    for row,f in zip(rows,range(begin,end)):
                        market_pose(q,f,row)
                        if g['last'] is not None:market_step(g['last'],row)
                        g['last']=row
                elif route=='city_bus':
                    meta=r.get('city_bus_meta',{});sig=city_bus_meta(meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('city_bus_rows')
                    if r.get('actor') is not None or meta.get('seed')!=q['layout'] or meta.get('world')!='quiet-city-bus-v1-'+str(q['layout'])+'-'+str(q['bus_group']) or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing actual city bus frame evidence')
                    g=city_bus_groups.setdefault(route_world_key(q),{'sig':sig,'last':None})
                    if g['sig']!=sig:raise ValueError('City bus scenery or pinned assets changed between shards')
                    prev=r.get('city_bus_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('City bus discontinuity across shards')
                    for row,f in zip(rows,range(begin,end)):
                        city_bus_row(row,f)
                        if g['last'] is not None:city_bus_step(g['last']['steps'][-1],row['steps'][0])
                        g['last']=row
                elif route=='civilian_ferry':
                    meta=r.get('ferry_meta',{});sig=ferry_meta(meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('ferry_rows')
                    if r.get('actor') is not None or meta.get('seed')!=q['layout'] or meta.get('world')!='calm-car-ferry-v1-'+str(q['layout'])+'-'+str(q['ferry_group']) or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing actual ferry frame evidence')
                    g=ferry_groups.setdefault(route_world_key(q),{'sig':sig,'last':None})
                    if g['sig']!=sig:raise ValueError('Ferry scenery or pinned assets changed between shards')
                    prev=r.get('ferry_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Ferry discontinuity across shards')
                    for row,f in zip(rows,range(begin,end)):
                        ferry_row(row,f)
                        if g['last'] is not None:ferry_step(g['last']['steps'][-1],row['steps'][0])
                        g['last']=row
                elif route=='sailing_yacht':
                    meta=r.get('yacht_meta',{});sig=yacht_meta(meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('yacht_rows')
                    if r.get('actor') is not None or meta.get('seed')!=q['layout'] or meta.get('world')!='calm-sailing-yacht-v1-'+str(q['layout'])+'-'+str(q['yacht_group']) or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing actual yacht frame evidence')
                    g=yacht_groups.setdefault(route_world_key(q),{'sig':sig,'last':None})
                    if g['sig']!=sig:raise ValueError('Yacht scenery or pinned assets changed between shards')
                    prev=r.get('yacht_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Yacht discontinuity across shards')
                    for row,f in zip(rows,range(begin,end)):
                        yacht_row(row,f)
                        if g['last'] is not None:yacht_step(g['last']['steps'][-1],row['steps'][0])
                        g['last']=row
                elif route=='orbital_visual':
                    meta=r.get('orbital_meta',{});sig=orbital_meta(meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('orbital_rows')
                    if r.get('actor') is not None or meta.get('seed')!=q['layout'] or meta.get('world')!='fictional-civilian-satellite-v1-'+str(q['layout'])+'-'+str(q['orbital_group']) or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing actual orbital frame evidence')
                    g=orbital_groups.setdefault(route_world_key(q),{'sig':sig,'last':None})
                    if g['sig']!=sig:raise ValueError('Orbital scenery or pinned assets changed between shards')
                    prev=r.get('orbital_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Orbital discontinuity across shards')
                    for row,f in zip(rows,range(begin,end)):
                        orbital_row(row,f)
                        if g['last'] is not None:orbital_step(g['last']['steps'][-1],row['steps'][0])
                        g['last']=row
                elif route=='bicycle':
                    meta=r.get('bike_meta',{});sig=bike_meta(meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('bike_rows')
                    if r.get('actor') is not None or meta.get('seed')!=q['layout'] or meta.get('world')!='generic-female-cyclist-v1-'+str(q['layout'])+'-'+str(q['bicycle_group']) or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing actual cyclist frame evidence')
                    g=bike_groups.setdefault(route_world_key(q),{'sig':sig,'last':None})
                    if g['sig']!=sig:raise ValueError('Cyclist scenery or pinned assets changed between shards')
                    prev=r.get('bike_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Cyclist discontinuity across shards')
                    for row,f in zip(rows,range(begin,end)):
                        bike_row(row,f)
                        if g['last'] is not None:bike_step(g['last']['steps'][-1],row['steps'][0])
                        g['last']=row
                elif route=='horse_cart':
                    meta=r.get('carriage_meta',{});sig=carriage_meta(meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('carriage_rows')
                    if r.get('actor') is not None or meta.get('seed')!=q['layout'] or meta.get('world')!='generic-wooden-horse-cart-v1-'+str(q['layout'])+'-'+str(q['carriage_group']) or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing actual horse cart frame evidence')
                    g=carriage_groups.setdefault(route_world_key(q),{'sig':sig,'last':None})
                    if g['sig']!=sig:raise ValueError('Horse cart scenery or pinned assets changed between shards')
                    prev=r.get('carriage_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Horse cart discontinuity across shards')
                    for row,f in zip(rows,range(begin,end)):
                        carriage_row(row,f)
                        if g['last'] is not None:carriage_step(g['last']['steps'][-1],row['steps'][0])
                        g['last']=row
                elif route=='articulated_truck':
                    meta=r.get('hauler_meta',{});sig=hauler_meta(meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('hauler_rows')
                    if r.get('actor') is not None or meta.get('seed')!=q['layout'] or meta.get('world')!='generic-articulated-hauler-v1-'+str(q['layout'])+'-'+str(q['articulated_truck_group']) or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing actual articulated hauler frame evidence')
                    g=hauler_groups.setdefault(route_world_key(q),{'sig':sig,'last':None})
                    if g['sig']!=sig:raise ValueError('Articulated hauler scenery or pinned assets changed between shards')
                    prev=r.get('hauler_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Articulated hauler discontinuity across shards')
                    for row,f in zip(rows,range(begin,end)):
                        hauler_row(row,f)
                        if g['last'] is not None:hauler_step(g['last']['steps'][-1],row['steps'][0])
                        g['last']=row
                elif route=='civilian_aircraft':
                    meta=r.get('aircraft_meta',{});sig=aircraft_meta(meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('aircraft_rows')
                    if r.get('actor') is not None or meta.get('seed')!=q['layout'] or meta.get('world')!='regional-turboprop-v1-'+str(q['layout'])+'-'+str(q['aircraft_group']) or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing actual civilian aircraft frame evidence')
                    g=aircraft_groups.setdefault(route_world_key(q),{'sig':sig,'last':None})
                    if g['sig']!=sig:raise ValueError('Civilian aircraft world or pinned asset changed between shards')
                    prev=r.get('aircraft_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Civilian aircraft discontinuity across shards')
                    for row,f in zip(rows,range(begin,end)):
                        aircraft_row(row,f)
                        if not all(isinstance(row.get(k),(int,float)) and row[k]>200 for k in ('worldClearance','cameraClearance')):raise ValueError('Missing civilian aircraft terrain clearance')
                        if g['last'] is not None:aircraft_step(g['last']['steps'][-1],row['steps'][0])
                        g['last']=row
                elif route=='steam_rail':
                    meta=r.get('steam_meta',{});sig=steam_meta(meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('steam_rows')
                    if r.get('actor') is not None or meta.get('seed')!=q['layout'] or meta.get('world')!='steam-rail-v1-'+str(q['layout'])+'-'+str(q['rail_group']) or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing native railway frame evidence')
                    g=steam_groups.setdefault(route_world_key(q),{'sig':sig,'last':None})
                    if g['sig']!=sig:raise ValueError('Steam railway asset/world changed across shards')
                    prev=r.get('steam_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (g['last'] is None or prev!=g['last']['pose'])):raise ValueError('Rail discontinuity across shards')
                    for row,f in zip(rows,range(begin,end)):
                        steam_row(row,f)
                        if g['last'] is not None:steam_step(g['last']['steps'][-1],row['steps'][0])
                        g['last']=row
                elif route=='waterfall':
                    meta=r.get('waterfall_meta',{});sig=waterfall_meta(meta)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('waterfall_rows')
                    if r.get('actor') is not None or meta.get('seed')!=q['layout'] or meta.get('world')!='mountain-fall-v1-'+str(q['layout'])+'-'+str(q['waterfall_group']) or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing exact waterfall per-frame evidence')
                    for row,f in zip(rows,range(begin,end)):waterfall_row(row,f,meta['fallH'])
                    g=waterfall_groups.setdefault(route_world_key(q),{'sig':sig,'rows':[]})
                    if g['sig']!=sig:raise ValueError('Waterfall geometry or assets changed across shards')
                    prev=r.get('waterfall_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (not g['rows'] or prev!=g['rows'][-1]['pose'])):raise ValueError('Waterfall discontinuity across shards')
                    g['rows'].extend(rows)
                elif route=='ocean':
                    ocean_meta(r)
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('ocean_rows')
                    if r.get('actor') is not None or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing ocean per-frame evidence')
                    for row,f in zip(rows,range(begin,end)):ocean_row(row,f)
                    g=ocean_groups.setdefault(route_world_key(q),[])
                    prev=r.get('ocean_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (not g or not vehicle_digest(prev) or prev!=g[-1]['pose'])):raise ValueError('Ocean discontinuity across shards')
                    g.extend(rows)
                elif route=='road_vehicle':
                    vehicle_meta(r)
                    if vehicle_sha is None:vehicle_sha=r['vehicleSha']
                    if vehicle_sha!=r['vehicleSha']:raise ValueError('Vehicle model bytes changed within story')
                    begin=seg['offset']+seg['start'];end=seg['offset']+seg['end'];rows=r.get('vehicle_rows')
                    if r.get('actor') is not None or not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing road vehicle per-frame evidence')
                    for row,f in zip(rows,range(begin,end)):vehicle_row(row,f)
                    g=vehicle_groups.setdefault(route_world_key(q),[])
                    prev=r.get('vehicle_previous_pose')
                    if (begin==0 and prev is not None) or (begin>0 and (not g or not vehicle_digest(prev) or prev!=g[-1]['pose'])):raise ValueError('Road vehicle discontinuity across shards')
                    g.extend(rows)
                elif route=='grounded':
                    actor=q['actor_profile']['id'];digest=r.get('modelSha256')
                    if r.get('actor')!=actor or not isinstance(digest,str) or len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest):raise ValueError('No verified shard actor')
                    if cast_hashes.setdefault(actor,digest)!=digest:raise ValueError('Actor identity changed across shards')
                    if q.get('tevy_forest') and (r.get('tevyTrees',0)<100 or r.get('tevyFerns',0)<25 or r.get('tevyAnchorError',1)>.026 or r.get('tevyWindVertices',0)<10000 or len(r.get('tevyLODs',[]))!=3 or not all(r['tevyLODs'])):raise ValueError('Missing verified textured forest shard evidence')
                    if q.get('moss_forest') and (r.get('mossUnderstory',0)<12000 or r.get('mossGroundSamples',0)<20 or not isinstance(r.get('mossGroundError'),(int,float)) or not 0<=r['mossGroundError']<=.08):raise ValueError('Missing moss understory contact evidence')
                    if q.get('gait_track'):
                        if r.get('gait')!=q.get('gait','walk') or any(not isinstance(r.get(k),(int,float)) or not 0<=r[k]<=3.85 for k in ('gait_speed_start','gait_speed_end','gait_speed_max')) or not isinstance(r.get('gait_min_sole_gap'),(float,int)) or r['gait_min_sole_gap']<-.014 or not isinstance(r.get('gait_max_trail_offset'),(int,float)) or not 0<=r['gait_max_trail_offset']<.65 or not isinstance(r.get('gait_flight_frames'),int) or not 0<=r['gait_flight_frames']<=seg['end']-seg['start']:raise ValueError('Missing verified gait evidence')
                    if q.get('gait_camera_version')=='clearance-v1':
                        samples=r.get('gait_visibility_samples')
                        frames=sorted({seg['offset']+seg['start'],seg['offset']+(seg['start']+seg['end'])//2,seg['offset']+seg['end']-1})
                        if not isinstance(samples,list) or len(samples)!=len(frames):raise ValueError('Missing sampled camera visibility evidence')
                        for v,f in zip(samples,frames):
                            if v.get('world_frame')!=f or not isinstance(v.get('actorPixels'),int) or v['actorPixels']<35 or not isinstance(v.get('visiblePixels'),int) or not 0<=v['visiblePixels']<=v['actorPixels']+3 or not isinstance(v.get('ratio'),(int,float)) or not .9<=v['ratio']<=1 or abs(v['ratio']-min(1,v['visiblePixels']/v['actorPixels']))>1e-6:raise ValueError('Invalid camera visibility evidence')
                        if r.get('gait_min_visibility')!=min(v['ratio'] for v in samples):raise ValueError('Camera visibility aggregate mismatch')
                elif route=='stationary':
                    from scene_route import route_world_key
                    actor=q['actor_profile']['id'];digest=r.get('modelSha256')
                    if r.get('actor')!=actor or not isinstance(digest,str) or len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest):raise ValueError('Missing stationary actor evidence')
                    if cast_hashes.setdefault(actor,digest)!=digest:raise ValueError('Stationary actor changed across shards')
                    if r.get('tevyTrees',0)<100 or r.get('tevyFerns',0)<25 or r.get('tevyAnchorError',1)>.026 or r.get('tevyWindVertices',0)<10000 or len(r.get('tevyLODs',[]))!=3 or not all(r['tevyLODs']):raise ValueError('Missing stationary textured terrain evidence')
                    if r.get('stationaryBackdropTrees',0)<32 or r.get('stationaryBackdropGrass',0)<8000 or r.get('backdropGroundSamples',0)<16 or not isinstance(r.get('backdropGroundError'),(int,float)) or not 0<=r['backdropGroundError']<=.08:raise ValueError('Missing stationary backdrop evidence')
                    limit=min(.085,.075*q['actor_profile']['height_m']/1.70)
                    if not isinstance(r.get('correctionLimit'),(float,int)) or abs(r['correctionLimit']-limit)>1e-8:raise ValueError('Stationary scale-relative correction contract mismatch')
                    if q.get('ground_cover')=='curl-v1' and (r.get('curlGrassBlades',0)<10000 or r.get('curlGrassGroundSamples',0)<5 or not isinstance(r.get('curlGrassGroundError'),(int,float)) or not 0<=r['curlGrassGroundError']<=.00002 or r.get('curlGrassMinClearance',0)<.1799):raise ValueError('Missing curled ground contact proof')
                    rows=r.get('stationary_rows');begin=seg['offset']+seg['start'];end=seg['offset']+seg['end']
                    if not isinstance(rows,list) or len(rows)!=end-begin:raise ValueError('Missing stationary per-frame evidence')
                    def numeric(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
                    for row,f in zip(rows,range(begin,end)):
                        pos=row.get('root')
                        if row.get('frame')!=f or not isinstance(pos,list) or len(pos)!=3 or not all(numeric(v) for v in pos) or not all(numeric(row.get(k)) for k in ('speed','crouch','min_gap','max_planted','hip_y','max_correction')) or not 0<=row['speed']<=.05 or not 0<=row['crouch']<=.83 or row['min_gap']<-.014 or not 0<=row['max_correction']<=limit or not 0<=row['max_planted']<=.03 or not isinstance(row.get('airborne'),bool) or row.get('phase') not in ('GROUNDED','TAKEOFF','AIRBORNE','LANDING') or row.get('accepted') not in (None,True):raise ValueError('Stationary frame physics evidence invalid')
                        if q.get('camera_version')=='director-v1':camera_groups[seg['shot']]=verify_camera(q,f-seg['offset'],row.get('camera'),pos,camera_groups.get(seg['shot']))
                    samples=r.get('stationary_visibility_samples');frames=sorted({begin,seg['offset']+(seg['start']+seg['end'])//2,end-1})
                    if not isinstance(samples,list) or len(samples)!=len(frames):raise ValueError('Missing stationary depth evidence')
                    for v,f in zip(samples,frames):
                        if v.get('world_frame')!=f or not isinstance(v.get('actorPixels'),int) or v['actorPixels']<35 or not isinstance(v.get('visiblePixels'),int) or not 0<=v['visiblePixels']<=v['actorPixels']+3 or not numeric(v.get('ratio')) or not .9<=v['ratio']<=1 or abs(v['ratio']-min(1,v['visiblePixels']/v['actorPixels']))>1e-6:raise ValueError('Stationary visibility evidence invalid')
                    group=stationary_groups.setdefault(route_world_key(q),{'track':q['stationary_track'],'frames':q['stationary_frames'],'rows':[]})
                    prev=r.get('stationary_previous_pose')
                    def valid_digest(v):return isinstance(v,str) and len(v)==64 and all(c in '0123456789abcdef' for c in v)
                    if not all(valid_digest(row.get('pose')) for row in rows) or (begin==0 and prev is not None) or (begin>0 and (not group['rows'] or not valid_digest(prev) or prev!=group['rows'][-1]['pose'])):raise ValueError('Stationary rig discontinuity across shards')
                    group['rows'].extend(rows)
                elif route=='crowd':
                    expected_count=q['crowd_count']+bool(q.get('actor_profile'));digest=r.get('rosterSha256')
                    if r.get('crowdCount')!=expected_count or not isinstance(digest,str) or len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest):raise ValueError('Missing crowd roster evidence')
                    if not isinstance(r.get('crowd_min_spacing'),(float,int)) or not .75<=r['crowd_min_spacing'] or not isinstance(r.get('crowd_max_planted_sole_abs_m'),(float,int)) or not 0<=r['crowd_max_planted_sole_abs_m']<=.035:raise ValueError('Invalid crowd clearance evidence')
                    if crowd_hashes.setdefault(crowd_world_id(q),digest)!=digest:raise ValueError('Crowd roster changed across shards')
                    if q.get('actor_profile'):
                        actor=q['actor_profile']['id'];digest=r.get('modelSha256')
                        if r.get('actor')!=actor or not isinstance(digest,str) or len(digest)!=64 or any(c not in '0123456789abcdef' for c in digest):raise ValueError('Missing lead identity in crowd')
                        if cast_hashes.setdefault(actor,digest)!=digest:raise ValueError('Lead changed across crowd shards')
                elif route=='interior' and r.get('room')!=q['interior_kind']:raise ValueError('Interior room mismatch')
                elif route=='dune':
                    if r.get('duneSeed')!=q['layout'] or not isinstance(r.get('dune_clearance'),(int,float)) or r['dune_clearance']<2 or not isinstance(r.get('dune_time'),(int,float)) or abs(r['dune_time']-(seg['offset']+seg['end']-1)/30)>1e-7 or r.get('dune_triangles',0)<1000:raise ValueError('Dune source or time mismatch')
                elif route=='city':
                    if r.get('citySeed')!=q['layout'] or r.get('city_collisions')!=0 or not isinstance(r.get('city_clock'),(int,float)) or abs(r['city_clock']-(seg['offset']+seg['end'])/30)>1e-7:raise ValueError('City seed, clearance or clock mismatch')
                elif route=='historical':
                    if r.get('townSeed')!=q['layout'] or r.get('town_houses')!=8 or r.get('town_props')!=4 or r.get('town_footprints')!=32 or r.get('fictional') is not True or r.get('actor') is not None or not isinstance(r.get('town_door_error_m'),(int,float)) or not 0<=r['town_door_error_m']<.025 or not isinstance(r.get('town_house_gap_m'),(int,float)) or r['town_house_gap_m']<.7 or not isinstance(r.get('town_door_clearance_m'),(int,float)) or r['town_door_clearance_m']<3.2 or not isinstance(r.get('town_barrel_error_m'),(int,float)) or not 0<=r['town_barrel_error_m']<.04 or not isinstance(r.get('town_time'),(int,float)) or abs(r['town_time']-(seg['offset']+seg['end']-1)/30)>1e-7:raise ValueError('Historical town source/contact mismatch')
                elif route=='planet' and (r.get('preset')!=q['space_preset'] or r.get('fictional') is not True):raise ValueError('Celestial illustration mismatch')
        next_frame=m['end']
    if next_frame!=total:raise ValueError('Incomplete timeline')
    for g in stationary_groups.values():
        rows=g['rows'];a,b,c=(x['frame'] for x in g['track']);first=rows[0];last=rows[-1]
        if len(rows)!=g['frames'] or [r['frame'] for r in rows]!=list(range(g['frames'])):raise ValueError('Incomplete stationary action clock')
        if max(r['crouch'] for r in rows[a:b])<.8 or first['hip_y']-min(r['hip_y'] for r in rows[a:b])<.20 or rows[c-1]['crouch']>.05:raise ValueError('Crouch or stand action did not occur')
        if rows[c]['accepted'] is not True or sum(r['airborne'] for r in rows[c:])<10 or not any(r['phase']=='LANDING' for r in rows[c:]) or any(r['airborne'] for r in rows[:c]) or max(r['root'][1] for r in rows[c:])-first['root'][1]<.20 or last['phase']!='GROUNDED' or last['airborne'] or abs(last['root'][1]-first['root'][1])>.03:raise ValueError('Jump or landing action did not occur')
        if max(math.hypot(r['root'][0]-first['root'][0],r['root'][2]-first['root'][2]) for r in rows)>.08:raise ValueError('Stationary horizontal drift exceeded tolerance')
    for rows in vehicle_groups.values():
        if [r['frame'] for r in rows]!=list(range(len(rows))):raise ValueError('Discontinuous road vehicle frame clock')
        if len(rows)>=51 and (rows[-1]['speed']<1.1 or rows[0]['position'][2]-rows[-1]['position'][2]<.5 or abs(rows[-1]['rotations'][0]-rows[0]['rotations'][0])<1):raise ValueError('Planned driving action not reached')
    for rows in ocean_groups.values():
        if [r['frame'] for r in rows]!=list(range(len(rows))):raise ValueError('Discontinuous ocean clock')
    return ordered
