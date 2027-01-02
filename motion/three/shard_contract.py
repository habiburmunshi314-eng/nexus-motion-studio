"""Frame-accurate lab shard planning; identity and original per-shot clock preserved."""
from hashlib import sha256
import json
from pathlib import Path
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
    ordered=sorted(manifests,key=lambda m:m['start']);cast_hashes={};crowd_hashes={};mode=None
    if not ordered:raise ValueError('No shard manifests')
    for m in ordered:
        if m.get('plan_id')!=target or m.get('start')!=next_frame or m.get('end',0)<=next_frame or m.get('end')>total or m.get('frames')!=m['end']-m['start'] or m.get('size')!=[1080,1920] or m.get('fps')!=30 or m.get('status')!='shard_rendered_lab':
            raise ValueError('Missing, duplicate, mismatched or invalid shard')
        # All mixed/grounded shards must preserve the exact roster digest and
        # report the real route for every timeline-covered shot.
        backend=m.get('backend','procedural')
        if mode is None:mode=backend
        if mode!=backend:raise ValueError('Shard backend mismatch')
        if backend in ('mixed','grounded','interior','planet','crowd','city','dune','historical'):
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
                if route=='grounded':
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
    return ordered
