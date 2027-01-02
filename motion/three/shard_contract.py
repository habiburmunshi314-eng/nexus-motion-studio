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
    ordered=sorted(manifests,key=lambda m:m['start'])
    if not ordered:raise ValueError('No shard manifests')
    for m in ordered:
        if m.get('plan_id')!=target or m.get('start')!=next_frame or m.get('end',0)<=next_frame or m.get('end')>total or m.get('frames')!=m['end']-m['start'] or m.get('size')!=[1080,1920] or m.get('fps')!=30 or m.get('status')!='shard_rendered_lab':
            raise ValueError('Missing, duplicate, mismatched or invalid shard')
        next_frame=m['end']
    if next_frame!=total:raise ValueError('Incomplete timeline')
    return ordered
