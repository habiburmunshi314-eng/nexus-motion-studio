"""Local sample schedule for an exact full-duration NEXUS lab plan.

This is a planning aid only. It never shortens the timeline, renders, uploads
a script, or claims that sampled frames prove every intervening physics tick.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from plan_lab_job import build
from scene_route import route_world_key

def _world_key(q,route):
    # Route/world identity, not user narration. The exact key can contain
    # actor attributes, so expose only a local digest in the schedule.
    return hashlib.sha256(json.dumps([route,route_world_key(q)],sort_keys=True,
                                    separators=(',',':'),default=str).encode()).hexdigest()

def schedule(shots,meta,budget=12):
    if type(budget) is not int or not 10<=budget<=15:
        raise ValueError('Choose 10–15 representative frames')
    if not shots or len(shots)!=len(meta.get('routes',[])):
        raise ValueError('Expected complete validated lab plan')
    if meta.get('proof'):
        raise ValueError('Representative selection requires a full plan, not a smoke-capped plan')
    frames=meta['frames']
    groups=defaultdict(list)
    shot_ranges=[]
    cursor=0
    for i,(q,r) in enumerate(zip(shots,meta['routes'])):
        start=q['start'];end=start+q['frames']
        if start!=cursor or end<=start:
            raise ValueError('Noncontiguous full plan')
        cursor=end
        world=_world_key(q,r)
        shot_ranges.append((start,end,i,r,world))
        groups[world].append((start,end))
    if cursor!=frames:raise ValueError('Frame total mismatch')
    limit=min(frames,budget)
    chosen=set()
    def add(n):
        if 0<=n<frames and len(chosen)<limit: chosen.add(n)
    # Every distinct world gets a sample if budget permits. Prioritize
    # separate routes, then choose underrepresented worlds across time.
    by_route=defaultdict(list)
    for w,spans in groups.items():
        r=next(row[3] for row in shot_ranges if row[4]==w)
        total=sum(b-a for a,b in spans);offset=(total-1)//2
        for a,b in spans:
            if offset<b-a:
                by_route[r].append((a+offset,w));break
            offset-=b-a
    for r in sorted(by_route):
        by_route[r].sort()
    rounds=max(map(len,by_route.values()))
    for k in range(rounds):
        for r in sorted(by_route):
            if k<len(by_route[r]):add(by_route[r][k][0])
    # Timeline edges, caption/shot joins, and the largest uncovered temporal
    # gap matter for actual action/continuity. Preserve original clocks.
    add(0);add(frames-1)
    boundaries={n for a,b,*_ in shot_ranges for n in (a,b-1)}
    def distance(n):return min((abs(n-x) for x in chosen),default=frames)
    while len(chosen)<limit and boundaries-chosen:
        add(max(boundaries-chosen,key=lambda n:(distance(n),-n)))
    while len(chosen)<limit:
        # A farthest-point selection over real timeline, deterministic.
        add(max((n for n in range(frames) if n not in chosen),key=lambda n:(distance(n),-n)))
    rows=[]
    for n in sorted(chosen):
        a,b,i,r,w=next(row for row in shot_ranges if row[0]<=n<row[1])
        rows.append({'frame':n,'shot':i,'shot_local_frame':n-a,'route':r,
                     'world_digest':w,'range':{'start':n,'end':n+1}})
    covered={r['world_digest'] for r in rows}
    return {'status':'planned_samples_not_rendered','plan_id':meta['plan_id'],
            'full_frames':frames,'sample_budget':budget,'sample_count':len(rows),
            'worlds_total':len(groups),'worlds_covered':len(covered),
            'uncovered_world_digests':sorted(set(groups)-covered),
            'samples':rows,'physics_ticks_not_validated':True,'concatenate_samples':False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('script',type=Path)
    p.add_argument('--budget',type=int,default=12)
    p.add_argument('--textured-lead',action='store_true')
    p.add_argument('--textured-forest',action='store_true')
    p.add_argument('--semantic-synonyms',action='store_true')
    p.add_argument('--semantic-context',action='store_true',help='Opt-in exact adjacent actor binding on full original clock')
    args=p.parse_args()
    shots,_,meta=build(args.script.read_text(encoding='utf-8'),textured_lead=args.textured_lead,
                       textured_forest=args.textured_forest,semantic_synonyms=args.semantic_synonyms,semantic_context=args.semantic_context)
    print(json.dumps(schedule(shots,meta,args.budget),indent=2))
if __name__=='__main__':main()
