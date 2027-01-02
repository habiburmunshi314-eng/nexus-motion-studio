"""Build one immutable script roster and per-world pedestrian manifests.
The same actual GLB bytes can be transferred to every independent render shard.
"""
from pathlib import Path
import json,sys,hashlib,os
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT.parent))
from scene_route import validate_plan_routes,crowd_world_id
from crowd_cast_plan import profiles
from prepare_cast import generate
from prepare_humans import GEN

def prepare(raw,shots,*,textured_lead=False):
    routes=validate_plan_routes(shots,'mixed')
    if any(bool(q.get('textured_lead'))!=textured_lead for q,route in zip(shots,routes) if q.get('actor_profile') and route not in ('rocketbox','rocketbox_walk','rocketbox_seat','rocketbox_sit','rocketbox_pickup')):raise ValueError('Wardrobe mode disagrees with immutable plan')
    background=profiles(raw) if 'crowd' in routes else []
    ordered={}
    for q,route in zip(shots,routes):
        if route in ('rocketbox','rocketbox_walk','rocketbox_seat','rocketbox_sit','rocketbox_pickup'):continue
        p=q.get('actor_profile')
        if p:
            if p['id'] in ordered and ordered[p['id']]!=p:raise ValueError('Conflicting lead profile')
            ordered[p['id']]=p
    for p in background:ordered[p['id']]=p
    records=generate([[{'actor_profile':p} for p in ordered.values()]],textured_lead=textured_lead) if ordered else []
    rec={r['id']:r for r in records}
    if len(rec)!=len(ordered):raise ValueError('Incomplete immutable roster')
    worlds={}
    for q,route in zip(shots,routes):
        if route!='crowd':continue
        key=crowd_world_id(q);lead=(q.get('actor_profile') or {}).get('id')
        ids=([lead] if lead else [])+[p['id'] for p in background[:q['crowd_count']]]
        if len(ids)!=q['crowd_count']+bool(lead):raise ValueError('Background roster incomplete')
        if len(set(ids))!=len(ids):raise ValueError('Lead duplicated in crowd roster')
        rr=[rec[i] for i in ids]
        digest=hashlib.sha256('\n'.join(f"{r['id']}:{r['sha256']}" for r in rr).encode()).hexdigest()
        worlds[key]={'actors':rr,'rosterSha256':digest,'lead':lead,'count':q['crowd_count'],'world':{'seed':q['layout'],'biome':q['location'],'light':q['light']}}
    out=GEN/'profile_tests';out.mkdir(parents=True,exist_ok=True)
    (out/'crowd_worlds.json').write_text(json.dumps({'worlds':worlds},indent=2))
    if not records:(out/'cast_manifest.json').write_text('{"actors":[]}')
    return records,worlds
if __name__=='__main__':
    mode=os.getenv('NEXUS_TEXTURED_LEAD','false').lower()
    if mode not in ('true','false'):raise ValueError('Invalid wardrobe mode')
    prepare(Path(sys.argv[1]).read_text(encoding='utf-8'),json.loads(Path(sys.argv[2]).read_text()),textured_lead=mode=='true')
