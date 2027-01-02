"""Build a deterministic full lab plan and route-bounded native shards.
The source script is data, never evaluated as shell or executable code.
"""
from pathlib import Path
import sys,json,os,re
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT.parent))
from planner import plan
from scene_route import validate_plan_routes, route_world_key, outdoor_eligible, adult
from shard_contract import plan_id
from scenic_mist_contract import select_scenic_mist
from far_fir_contract import select_far_fir
from woodland_dressing_contract import select_woodland_dressing
from fort_contract import select_fort
from historic_library_contract import select_library
from alpine_contract import select_alpine
from tropical_contract import select_tropical
from rocketbox_backdrop_contract import select_backdrop
LIMITS={'grounded':60,'procedural':60,'interior':60,'planet':90,'crowd':15,'city':12,'dune':60,'historical':15,'stationary':30,'road_vehicle':15,'ocean':45,'waterfall':24,'steam_rail':12,'civilian_aircraft':15,'city_bus':15,'civilian_ferry':15,'sailing_yacht':15,'orbital_visual':15,'bicycle':12,'horse_cart':12,'articulated_truck':12,'market_cloth':12,'rocketbox':12,'rocketbox_walk':12,'rocketbox_seat':12,'rocketbox_sit':12,'rocketbox_pickup':12,'schwarzschild':24,'windmill':12,'historical_fort':12,'historical_library':12,'autumn':12,'rain_path':12,'alpine_snow':12,'tropical_valley':12,'rbc':12,'volcano':12,'medaka':12}
def build(raw,smoke_frames=0,*,textured_lead=False,textured_forest=False,semantic_synonyms=False,semantic_context=False):
    if not isinstance(textured_lead,bool) or not isinstance(textured_forest,bool):raise ValueError('Invalid wardrobe mode')
    if not isinstance(raw,str) or not raw.strip() or len(raw)>30000:raise ValueError('Provide a bounded plain-text script')
    if not isinstance(smoke_frames,int) or smoke_frames<0 or smoke_frames>12:raise ValueError('Proof frame limit 0..12')
    if type(semantic_context) is not bool or semantic_context and smoke_frames:raise ValueError('Contextual route proof requires an unchanged full plan')
    shots=plan(raw,stationary=True,semantic_synonyms=semantic_synonyms,semantic_context=semantic_context)
    if any(q.get('stationary_track') for q in shots):
        if smoke_frames:raise ValueError('Stationary tracks cannot be shortened by smoke_frames')
        if not textured_lead:raise ValueError('Stationary route requires the audited high-detail textured lead')
        for q in shots:
            if q.get('stationary_track'):q['tevy_forest']=True
    if textured_lead:
        for q in shots:
            if q.get('actor_profile') and not q.get('rocketbox_version'):q['textured_lead']=True
    if textured_forest:
        for q in shots:
            if q.get('location')=='forest' and outdoor_eligible(q) and adult(q) and not q.get('rocketbox_version'):q['tevy_forest']=True
    if smoke_frames:
        start=0;rb_groups={}
        for q in shots:
            if q.get('rocketbox_version'):q['rocketbox_group']=rb_groups.setdefault(q['rocketbox_group'],start)
            q['frames']=min(q['frames'],smoke_frames);q['start']=start;start+=q['frames']
    # Each same-world gait timeline is immutable and copied to every shot,
    # including the first walk; seeking through a later shard replays it exactly.
    groups={}
    for q in shots:
        if q.get('actor_profile') and not q.get('crowd_count') and q.get('scene')=='walk' and not q.get('parked') and not q.get('rocketbox_version'):
            groups.setdefault(route_world_key(q),[]).append(q)
    for group in groups.values():
        if not any(q.get('gait')=='run' for q in group):continue
        track=[];start=0
        for q in group:
            end=start+q['frames'];track.append({'start':start,'end':end,'gait':q.get('gait','walk')});start=end
        if start>240:raise ValueError('Running trail world supports at most eight seconds before an explicit new world')
        moss=all(q.get('tevy_forest') for q in group) and any(re.search(r'\b(?:mossy|moss|kaai|kayi)\b',q['text'],re.I) for q in group)
        for q in group:
            q.update(gait_track=track,gait_camera_version='clearance-v1')
            if moss:q['moss_forest']=True
    for q in shots:
        if outdoor_eligible(q) and q.get('location')=='mountain' and q.get('scene') in ('mountain','forest','road') and q.get('actor_profile') is None and q.get('light')=='day':q['distant_relief']='thermal-slope-v1'
    # A forested mountain world may use the verified temperate distant stands.
    # Explicit barren, snow and tropical wording must not trigger temperate trees.
    mountain_groups={}
    for q in shots:
        if q.get('distant_relief'):mountain_groups.setdefault(route_world_key(q),[]).append(q)
    for group in mountain_groups.values():
        words=' '.join(q['text'] for q in group)
        if re.search(r'\b(?:forested|forest|woods|woodland|trees?|pine|conifers?|hara bhara|hare bhare|ped|pedon|jangal|jungle)\b',words,re.I) and not re.search(r'\b(?:barren|treeless|arid|desert|snow|snowy|banjar|registan|tropical|amazon|barf)\b',words,re.I):
            for q in group:q['distant_stands']='temperate-stand-v1'
            if re.search(r'\b(?:aerial|drone|panorama|panoramic|overview|vista|wide view|door tak|upar se|nazara|landscape view)\b',words,re.I) and not re.search(r'\b(?:ground level|from the ground|on the path|close.?up|zameen se|pass se)\b',words,re.I) and all(q['camera'] in ('push','arc','pull') for q in group):
                for q in group:q.update(scenic_forest='tevy-stands-v1',landscape_camera='arc-distance-v1')
    select_scenic_mist(shots,route_world_key)
    select_far_fir(shots,route_world_key)
    select_woodland_dressing(shots,route_world_key)
    select_fort(shots)
    select_library(shots)
    select_alpine(shots)
    select_tropical(shots)
    select_backdrop(shots)
    routes=validate_plan_routes(shots,'mixed')
    tasks=[];start=0
    for j,(q,route) in enumerate(zip(shots,routes)):
        end=start+q['frames']
        for a in range(start,end,LIMITS[route]):
            tasks.append({'index':len(tasks),'start':a,'end':min(a+LIMITS[route],end),'route':route,**({'bridge':True} if q.get('bridge_version') else {}),**({'woodland_scans':True} if q.get('woodland_dressing') else {}),**({'tevy':True} if q.get('tevy_forest') or q.get('scenic_forest') or route in ('historical','road_vehicle','waterfall','steam_rail','market_cloth','windmill','bicycle','horse_cart','articulated_truck') else {})})
        start=end
    if len(tasks)>128:raise ValueError('Too many public native shards; give a shorter script')
    assert tasks and tasks[0]['start']==0 and tasks[-1]['end']==sum(q['frames'] for q in shots)
    assert all(a['end']==b['start'] for a,b in zip(tasks,tasks[1:]))
    return shots,tasks,{'plan_id':plan_id(shots),'frames':start,'routes':routes,'needs_cast':any(r in ('grounded','crowd','stationary') for r in routes),'needs_vehicle':'road_vehicle' in routes,'needs_rocketbox':any(r in ('rocketbox','rocketbox_walk','rocketbox_seat','rocketbox_sit','rocketbox_pickup') for r in routes),'proof':bool(smoke_frames),**({'textured_lead':True} if textured_lead else {}),**({'textured_forest':True} if textured_forest else {})}
def main():
    batch=os.getenv('NEXUS_SYNTHETIC_BATCH_JSON','')
    selected=os.getenv('NEXUS_SYNTHETIC_BATCH_STORY','')
    first_mode=os.getenv('NEXUS_SYNTHETIC_BATCH_FIRST_FRAME_ONLY','false').lower()
    if first_mode not in ('true','false'):raise ValueError('Invalid synthetic first-frame proof mode')
    if first_mode=='true' and not (batch and selected):raise ValueError('First-frame proof requires synthetic batch and story')
    raw=os.getenv('NEXUS_LAB_SCRIPT','').strip()
    if not (batch or selected):raw=raw or (ROOT.parent.parent/'script.txt').read_text(encoding='utf-8')
    smoke=int(os.getenv('NEXUS_SMOKE_FRAMES','0'))
    mode=os.getenv('NEXUS_TEXTURED_LEAD','false').lower()
    if mode not in ('true','false'):raise ValueError('Invalid wardrobe mode')
    forest_mode=os.getenv('NEXUS_TEXTURED_FOREST','false').lower()
    if forest_mode not in ('true','false'):raise ValueError('Invalid textured forest mode')
    synonym_mode=os.getenv('NEXUS_SEMANTIC_SYNONYMS','false').lower()
    if synonym_mode not in ('true','false'):raise ValueError('Invalid semantic synonym mode')
    handoff=None
    if batch or selected:
        if not batch or not selected or os.getenv('NEXUS_LAB_SCRIPT','').strip() or any(x!='false' for x in (mode,forest_mode,synonym_mode)):
            raise ValueError('Synthetic batch proof cannot combine ordinary script or optional planning modes')
        from three.synthetic_batch_worker import build_synthetic_worker
        raw,shots,tasks,meta,handoff=build_synthetic_worker(batch,selected,smoke,first_frame_only=first_mode=='true')
    else:
        shots,tasks,meta=build(raw,smoke,textured_lead=mode=='true',textured_forest=forest_mode=='true',semantic_synonyms=synonym_mode=='true')
    dest=ROOT.parent/'output';dest.mkdir(exist_ok=True)
    (dest/'script.txt').write_text(raw,encoding='utf-8')
    (dest/'plan.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2))
    (dest/'lab_plan_manifest.json').write_text(json.dumps(meta,indent=2))
    (dest/'shards.json').write_text(json.dumps(tasks,indent=2))
    if handoff is not None:(dest/'batch_handoff.json').write_text(json.dumps(handoff,indent=2))
    print('Full timeline frames:',meta['frames'],'routes:',meta['routes'],'shards:',len(tasks),'proof:',meta['proof'])
    if os.getenv('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'],'a',encoding='utf-8') as f:
            f.write('matrix='+json.dumps({'include':tasks},separators=(',',':'))+'\nneeds_cast='+str(meta['needs_cast']).lower()+'\nneeds_vehicle='+str(meta['needs_vehicle']).lower()+'\nneeds_rocketbox='+str(meta['needs_rocketbox']).lower()+'\n')
if __name__=='__main__':main()
