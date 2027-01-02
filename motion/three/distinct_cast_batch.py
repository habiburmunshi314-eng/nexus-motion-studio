"""Optional batch-only source-asset uniqueness gate for real Rocketbox plans.

No renderer, network, new model, or implicit cross-job exclusivity. A caller
must keep this complete batch together or pass an explicit prior-used ledger.
All scripts are planned with existing guards before any renderer is run.
"""
from collections.abc import Mapping
from copy import deepcopy
import re
from .rocketbox_contract import (PINS,VERSION,actor_choices,eligible,plan_gesture,
                                validate_story_identity)
from .rocketbox_walk_contract import WALK_VERSION,eligible_walk

_MODEL_IDENTITY='rocketbox-model-v1'

# Only asset/prop fields may be changed *before* render. Every original actor
# profile, caption, timing, group, layout and camera stays exactly the same.
_MUTABLE=frozenset(('rocketbox_asset','rocketbox_prop','rocketbox_source_start'))
_MAX_BATCH=5


def _key(raw):
    return ' '.join(raw.casefold().split())


def _eligible_route(q):
    # A walking shot has a different physical/camera contract and no prop.
    # Preserve its exact existing route version; only source identity may change.
    if q.get('rocketbox_version')==WALK_VERSION:
        # Even a zero-valued source window is a stationary prop flag. The
        # batch refuses those keys by presence, not truthiness.
        if any(k in q for k in ('rocketbox_prop','rocketbox_source_start','stationary_version','stationary_track','gait','gait_track','textured_lead','tevy_forest')):
            return False
        return q.get('rocketbox_clip')=='walk' and eligible_walk(q)
    if q.get('rocketbox_version')==VERSION:return q.get('rocketbox_clip')!='walk' and eligible(q)
    return False


def _fixed(q):
    return {k:v for k,v in q.items() if k not in _MUTABLE}


def _reserved(used_assets):
    if isinstance(used_assets,(str,bytes)):
        raise ValueError('Use an explicit prior source-asset ID list')
    try:xs=tuple(used_assets)
    except TypeError as e:raise ValueError('Use an explicit prior source-asset ID list') from e
    if any(not isinstance(x,str) or x not in PINS['models'] for x in xs) or len(xs)!=len(set(xs)):
        raise ValueError('Unknown or duplicate prior source-asset ID')
    return set(xs)


def _options(raw, plan, reserved):
    records=validate_story_identity(plan)
    if len(records)!=1:
        raise ValueError('Distinct batch currently supports exactly one verified Rocketbox actor per script')
    actor_id,identity=next(iter(records.items()))
    if identity[0]!=_MODEL_IDENTITY:
        raise ValueError('Non-Rocketbox lead has no verified source-asset distinctness contract')
    actor_shots=[q for q in plan if q.get('actor_profile')]
    first=actor_shots[0]['actor_profile']
    if not all(q['actor_profile']==first and _eligible_route(q) for q in actor_shots):
        raise ValueError('Actor/profile or route differs within script')
    sex='female' if first['female'] else 'male'
    clips=tuple(sorted({q['rocketbox_clip'] for q in actor_shots}))
    # A supported lead's complete clip intersection is required. The existing
    # exact source candidate order is deterministic per story/profile.
    choices=actor_choices(story_key=_key(raw),actor_id=actor_id,clip='drink' if 'drink' in clips else clips[0],
                          sex=sex,used_assets=reserved)
    opts={}
    for asset in choices:
        if not set(clips).issubset(PINS['approvedPairs'][asset]):continue
        candidate=[]
        try:
            for q0 in plan:
                q=deepcopy(q0)
                if q.get('actor_profile'):
                    q=plan_gesture(q,story_key=_key(raw),clip=q['rocketbox_clip'],asset=asset)
                    if _fixed(q)!=_fixed(q0) or not _eligible_route(q):raise ValueError('Unexpected actor/plan mutation or route')
                candidate.append(q)
            # Validate every actual reallocated shot, not merely profile IDs.
            check=validate_story_identity(candidate)
            if check!={actor_id:(_MODEL_IDENTITY,asset,PINS['models'][asset]['sha256'])}:continue
        except ValueError:
            continue
        opts[asset]=candidate
    if not opts:raise ValueError('No unused verified actor supports the complete script')
    return actor_id,clips,opts


def _match(options, reserved):
    # Exact finite search (<=5 roles, <=5 assets). Constrained roles first,
    # then deterministic script IDs. Backtrack when greedy would waste the
    # only cup-compatible actor or other future scarce model.
    order=sorted(options,key=lambda key:(len(options[key]),key))
    used=set(reserved);used_hashes={PINS['models'][a]['sha256'] for a in reserved}
    allocation={}
    def solve(i):
        if i==len(order):return True
        key=order[i]
        for asset in options[key]:
            h=PINS['models'][asset]['sha256']
            if asset in used or h in used_hashes:continue
            used.add(asset);used_hashes.add(h);allocation[key]=asset
            if solve(i+1):return True
            del allocation[key];used.remove(asset);used_hashes.remove(h)
        return False
    if not solve(0):
        raise ValueError('Distinct Rocketbox cast exhausted: no complete unique source-asset assignment across scripts')
    return allocation


def build_distinct_batch(scripts,*,used_assets=()):
    """Plan 1–5 different scripts; success returns all, failure returns none.

    scripts: mapping of caller-owned unique IDs to plain script strings.
    Result: mapping of story IDs to ordinary lab plan/tasks/manifest plus
    allocation record and source SHA. No files written or native renders run.
    Scope: all visible actors are current verified generic Rocketbox routes.
    Unsupported scripts, repeated script text, or no complete unique allocation
    raise ValueError. Do not imply independent jobs reserve these assets.
    """
    # Mirror the existing direct lab entrypoint's static local import path.
    import sys
    from pathlib import Path
    here=str(Path(__file__).resolve().parent)
    if here not in sys.path:sys.path.insert(0,here)
    from . import plan_lab_job
    # plan_lab_job inserts its local parent and uses existing absolute imports.
    # Its ordinary build path remains the sole source of initial route plans.
    from scene_route import validate_plan_routes
    from shard_contract import plan_id
    if not isinstance(scripts,Mapping) or not 1<=len(scripts)<=_MAX_BATCH:
        raise ValueError('Provide one to five unique scripts as an explicit batch')
    if any(not isinstance(k,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,80}',k) or not isinstance(v,str) or not v.strip() or len(v)>30000 for k,v in scripts.items()):
        raise ValueError('Use bounded plain-text scripts and stable safe script IDs')
    if len({_key(v) for v in scripts.values()})!=len(scripts):
        raise ValueError('Batch script texts must differ')
    reserved=_reserved(used_assets)
    rows={};options={}
    for sid,raw in sorted(scripts.items()):
        p,t,m=plan_lab_job.build(raw)
        actor,clips,opts=_options(raw,p,reserved)
        rows[sid]=(t,m,actor,clips)
        options[sid]=opts
    alloc=_match(options,reserved)
    result={}
    for sid in sorted(alloc):
        asset=alloc[sid];p=options[sid][asset];t,m,actor,clips=rows[sid]
        routes=validate_plan_routes(p,'mixed')
        if routes!=m['routes']:raise ValueError('Unexpected route change after source assignment')
        # Existing shard tasks still reference the same route/timeline; only
        # plan ID changes to bind the exact final actor source.
        m={**m,'plan_id':plan_id(p)}
        result[sid]={'plan':p,'tasks':t,'manifest':m,
                     'cast':{'actor_id':actor,'asset':asset,'asset_sha256':PINS['models'][asset]['sha256'],
                             'clips':clips,'identity_mode':'explicit-distinct-batch-v1'}}
    if len({x['cast']['asset'] for x in result.values()})!=len(result) or len({x['cast']['asset_sha256'] for x in result.values()})!=len(result):
        raise ValueError('No complete distinct source assignment')
    return result


def _json_file(path,max_bytes=600000):
    """Bounded JSON object; duplicate keys cannot silently overwrite a story."""
    import json
    from pathlib import Path
    with Path(path).open('rb') as f:
        data=f.read(max_bytes+1)
    if len(data)>max_bytes:raise ValueError('Batch JSON exceeds bounded input size')
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError('Duplicate JSON story ID')
            d[k]=v
        return d
    return json.loads(data.decode('utf-8'),object_pairs_hook=unique)


def main(argv=None):
    """Opt-in local plan-only CLI; all plans and SHA ledger or no output."""
    import argparse,json,tempfile,shutil
    from pathlib import Path
    from hashlib import sha256
    parser=argparse.ArgumentParser(description='Plan one explicit distinct Rocketbox script batch; no rendering')
    parser.add_argument('--input',required=True,help='JSON object of 1–5 script IDs to script text')
    parser.add_argument('--output',required=True,help='New output directory; never overwrite')
    parser.add_argument('--used-asset',action='append',default=[],help='Previously reserved verified Rocketbox source asset ID')
    args=parser.parse_args(argv)
    dest=Path(args.output)
    try:
        if dest.exists() or dest.is_symlink():raise ValueError('Output already exists; refusing overwrite')
        if not dest.parent.is_dir():raise ValueError('Output parent directory must already exist')
        scripts=_json_file(args.input)
        result=build_distinct_batch(scripts,used_assets=args.used_asset)
        ledger={'format':'explicit-distinct-batch-v1',
                'stories':{sid:{**r['cast'],'plan_id':r['manifest']['plan_id']} for sid,r in result.items()},
                'prior_used':sorted(args.used_asset)}
        ledger['ledger_sha256']=sha256(json.dumps(ledger,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf-8')).hexdigest()
        stage=Path(tempfile.mkdtemp(prefix='.nexus-cast-plan-',dir=dest.parent))
        try:
            for sid,r in result.items():
                child=stage/sid;child.mkdir()
                for filename,obj in [('plan.json',r['plan']),('shards.json',r['tasks']),('lab_plan_manifest.json',r['manifest'])]:
                    (child/filename).write_text(json.dumps(obj,sort_keys=True,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            (stage/'cast_ledger.json').write_text(json.dumps(ledger,sort_keys=True,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            # Directory appears only after whole batch succeeds. No partial
            # case can write a ledger/plan or overwrite prior output.
            if dest.exists() or dest.is_symlink():raise ValueError('Output appeared mid-operation; refusing overwrite')
            stage.rename(dest)
        finally:
            if stage.exists():shutil.rmtree(stage)
    except (ValueError,TypeError,OSError,UnicodeError) as e:
        parser.exit(2,'Distinct cast batch held: '+str(e)+'\n')
    print('Planned',len(result),'distinct source actors; ledger SHA-256:',ledger['ledger_sha256'])
    return 0


if __name__=='__main__':
    raise SystemExit(main())
