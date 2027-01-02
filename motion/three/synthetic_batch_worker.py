"""Public proof-only worker plan adapter for fixed, synthetic script fixtures.
Arbitrary user scripts must NOT be routed through this public batch input.
"""
import json,tempfile
from pathlib import Path
from types import MappingProxyType
from .distinct_cast_batch import main as make_batch,_options
from .batch_handoff import validate_handoff

SYNTHETIC=MappingProxyType({
 'male-cup':'In a dry forest in daylight, an adult man sips from a cup.',
 'male-walk':'In a dry forest in daylight, an adult man walks along the trail.',
 'female-cup':'In a dry forest in daylight, an adult woman sips from a cup.',
 'female-door':'In a dry forest in daylight, an adult woman knocks on a closed wooden cabin door.',
 'male-wave':'In a dry forest in daylight, an adult man waves.',
})

def build_synthetic_worker(batch_json,story_id,smoke_frames,*,first_frame_only=False):
    if type(first_frame_only) is not bool:raise ValueError('Invalid first-frame proof mode')
    if type(smoke_frames) is not int or not 1<=smoke_frames<=12:raise ValueError('Public synthetic batch requires 1–12 smoke frames per caption shot')
    if not isinstance(batch_json,str) or len(batch_json)>4000:raise ValueError('Invalid bounded synthetic fixture object')
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError('Duplicate synthetic fixture ID')
            d[k]=v
        return d
    scripts=json.loads(batch_json,object_pairs_hook=unique)
    if not isinstance(scripts,dict) or not 1<=len(scripts)<=5 or any(k not in SYNTHETIC or SYNTHETIC[k]!=v for k,v in scripts.items()) or story_id not in scripts:
        raise ValueError('Only fixed public synthetic test fixtures are allowed; no private scripts')
    if first_frame_only and (scripts!=dict(SYNTHETIC) or smoke_frames!=1):
        raise ValueError('Five-worker first-frame proof requires all five exact synthetic fixtures and cap 1')
    # Generate a complete actual preallocation, then go through the same
    # independently validated handoff used by non-Workflow local planning.
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);f=d/'scripts.json';f.write_text(json.dumps(scripts));batch=d/'batch'
        make_batch(['--input',str(f),'--output',str(batch)])
        receipt=json.loads((batch/'cast_ledger.json').read_text())['ledger_sha256']
        full=validate_handoff(scripts,batch,story_id,receipt)
    # The ordinary proof builder rebases caption group starts when capped.
    # Reassign only the exact previously reserved source, using existing
    # route-specific validators rather than truncating a full plan manually.
    from . import plan_lab_job
    from scene_route import validate_plan_routes
    from shard_contract import plan_id
    raw=full['script'];p,t,m=plan_lab_job.build(raw,smoke_frames=smoke_frames)
    actor,clips,options=_options(raw,p,set())
    asset=full['cast']['asset']
    if actor!=full['cast']['actor_id'] or clips!=tuple(full['cast']['clips']) or asset not in options:raise ValueError('Reserved source not eligible under proof cap')
    p=options[asset]
    if validate_plan_routes(p,'mixed')!=m['routes']:raise ValueError('Capped worker route differs')
    if first_frame_only:
        # This is expressly a one-frame identity/setup smoke, not a complete
        # clip or caption preview. Preserve the ordinary already-validated
        # first caption's exact plan, source actor, original world clock and
        # full script/full plan receipt. Do not invent a shorter script.
        if len(clips)!=1 or not p or not t or p[0]['start']!=0 or p[0]['frames']!=1 or t[0]['index']!=0 or t[0]['start']!=0 or t[0]['end']!=1:
            raise ValueError('Unexpected synthetic first-frame proof timeline')
        if len(set(m['routes']))!=1:raise ValueError('First-frame proof requires one verified route')
        p=p[:1];t=t[:1]
        routes=validate_plan_routes(p,'mixed')
        if routes!=[t[0]['route']]:raise ValueError('First-frame route mismatch')
        m={**m,'frames':1,'routes':routes}
    m={**m,'plan_id':plan_id(p)}
    handoff={**full['handoff'],'full_plan_id':full['manifest']['plan_id'],'plan_id':m['plan_id'],'smoke_frames_per_shot':smoke_frames}
    if first_frame_only:handoff['first_frame_only']=True
    return raw,p,t,m,handoff
