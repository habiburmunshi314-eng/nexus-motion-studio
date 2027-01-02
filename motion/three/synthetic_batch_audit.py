"""Aggregate actual native one-frame worker receipts; no external calls."""
import argparse,json,re
from pathlib import Path
from .batch_handoff import canon,read_record
from .synthetic_batch_worker import SYNTHETIC,build_synthetic_worker
from .rocketbox_contract import validate_meta,validate_compact_row
from .rocketbox_walk_contract import verify_walk_meta,verify_compact_walk_row,verify_audit

def _strict_native(manifest,q,expected):
    h=expected['actor_sha256'];actor=q['actor_profile']['id']
    route='rocketbox_walk' if q['rocketbox_clip']=='walk' else 'rocketbox'
    if (not isinstance(manifest,dict) or manifest.get('status')!='lab_shards_joined_not_production_approved' or
        manifest.get('plan_id')!=expected['plan_id'] or type(manifest.get('frames')) is not int or manifest['frames']!=1 or
        manifest.get('ranges')!=[[0,1]] or manifest.get('size')!=[1080,1920] or manifest.get('fps')!=30 or
        manifest.get('backend')!='mixed' or not re.fullmatch(r'[0-9a-f]{64}',str(manifest.get('sha256','')))):
        raise ValueError('Missing exact one-frame joined native manifest')
    segments=manifest.get('segments')
    if not isinstance(segments,list) or len(segments)!=1:raise ValueError('Expected exactly one rendered native segment')
    row=segments[0]
    if (not isinstance(row,dict) or row.get('route')!=route or row.get('actor')!=actor or row.get('modelSha256')!=h or
        any(type(row.get(k)) is not int or row[k]!=v for k,v in
            {'shot':0,'frames':1,'global_start':0,'global_end':1,'world_offset':0,'world_frame_start':0,'world_frame_end':1}.items())):
        raise ValueError('Actual rendered actor/source/clock differs from receipt')
    # Recheck the persisted native frame evidence, not only the model hash.
    if route=='rocketbox_walk':
        meta=verify_walk_meta(q,row.get('rocketbox_walk_meta',{}))
        frames=row.get('rocketbox_walk_rows')
        if not isinstance(frames,list) or len(frames)!=1 or row.get('rocketbox_walk_previous_pose') is not None:raise ValueError('Incomplete walk frame evidence')
        verify_compact_walk_row(q,0,0,frames[0],meta)
        verify_audit(row.get('rocketbox_walk_audit',{}),frames[0],meta)
    else:
        meta=validate_meta(q,row.get('rocketbox_meta',{}))
        frames=row.get('rocketbox_rows')
        if not isinstance(frames,list) or len(frames)!=1 or row.get('rocketbox_previous_pose') is not None:raise ValueError('Incomplete stationary frame evidence')
        validate_compact_row(q,0,0,frames[0],meta)
    if meta.get('modelSha256')!=h or meta.get('asset')!=expected['actor_asset']:raise ValueError('Native model metadata differs')
    return {'actual_actor':actor,'actual_model_sha256':h,'asset':expected['actor_asset'],'route':route,
            'plan_id':expected['plan_id'],'native_frames':1,'joined_video_sha256':manifest['sha256']}

def verify_all(receipts,native):
    if set(receipts)!=set(SYNTHETIC) or set(native)!=set(SYNTHETIC):raise ValueError('Require all five and only five synthetic stories')
    results={};ledger=None
    for sid in sorted(SYNTHETIC):
        _,plan,_,_,expected=build_synthetic_worker(json.dumps(dict(SYNTHETIC)),sid,1,first_frame_only=True)
        if canon(receipts[sid])!=canon(expected):raise ValueError('Synthetic receipt differs from pinned complete batch')
        if ledger is None:ledger=expected['ledger_sha256']
        if ledger!=expected['ledger_sha256']:raise ValueError('Divergent batch ledger')
        results[sid]=_strict_native(native[sid],plan[0],expected)
    if len({r['actual_model_sha256'] for r in results.values()})!=5 or len({r['asset'] for r in results.values()})!=5:
        raise ValueError('Distinct source identity failed across actual native manifests')
    return {'status':'five_synthetic_native_source_identities_verified','ledger_sha256':ledger,
            'native_frames':sum(r['native_frames'] for r in results.values()),'stories':results,
            'scope':'one-frame source/setup smoke only, not full action or production approval'}

def discover(root,filename):
    root=Path(root)
    if not root.is_dir() or root.is_symlink():raise ValueError('Expected artifact download directory')
    items=list(root.iterdir())
    if len(items)!=5:raise ValueError('Expected exactly five downloaded artifact directories')
    rows={}
    for sid in SYNTHETIC:
        matches=[d for d in items if d.name.endswith('-synthetic-'+sid)]
        if len(matches)!=1 or matches[0].is_symlink() or not matches[0].is_dir():raise ValueError('Missing/duplicate synthetic artifact namespace')
        rows[sid]=read_record(matches[0]/filename)
    return rows

def main(argv=None):
    p=argparse.ArgumentParser(description='Reverify five actual synthetic worker native manifests')
    for k in ('receipts','native','output'):p.add_argument('--'+k,required=True)
    a=p.parse_args(argv)
    try:
        r=verify_all(discover(a.receipts,'batch_handoff.json'),discover(a.native,'joined_manifest.json'))
        with Path(a.output).open('x',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
    except (ValueError,TypeError,OSError,UnicodeError,KeyError) as e:p.exit(2,'Five-worker native audit held: '+str(e)+'\n')
    print('Verified five distinct actual source SHA-256s across',r['native_frames'],'native smoke frames; ledger',r['ledger_sha256'])
    return 0

if __name__=='__main__':raise SystemExit(main())
