"""Opt-in verified handoff of an existing distinct cast batch to one worker.
No renderer, network, default workflow changes, or trust in editable plan data.
"""
from hashlib import sha256
from pathlib import Path
import argparse,json,re,shutil,tempfile
from .distinct_cast_batch import build_distinct_batch,_json_file

def canon(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf-8')

def read_record(path):
    path=Path(path)
    if path.is_symlink() or not path.is_file():raise ValueError('Missing ordinary batch record: '+path.name)
    return _json_file(path,max_bytes=4_000_000)

def validate_handoff(scripts,batch_dir,story_id,expected_ledger_sha256):
    """Replan the entire batch, including every source SHA, before selecting one.
    Expected ledger SHA is the independent receipt from batch creation, NOT
    recovered from an untrusted edited ledger. Fail closed on source changes.
    """
    root=Path(batch_dir)
    if root.is_symlink() or not root.is_dir():raise ValueError('Expected ordinary batch directory')
    if not isinstance(expected_ledger_sha256,str) or not re.fullmatch(r'[a-f0-9]{64}',expected_ledger_sha256):raise ValueError('Exact expected batch ledger SHA required')
    ledger=read_record(root/'cast_ledger.json')
    if not isinstance(ledger,dict):raise ValueError('Invalid batch ledger')
    receipt=ledger.get('ledger_sha256')
    if receipt!=expected_ledger_sha256 or sha256(canon({k:v for k,v in ledger.items() if k!='ledger_sha256'})).hexdigest()!=receipt:
        raise ValueError('Batch ledger receipt mismatch')
    if not isinstance(ledger.get('prior_used'),list):raise ValueError('Invalid prior reservation ledger')
    expected=build_distinct_batch(scripts,used_assets=ledger['prior_used'])
    expected_ledger={'format':'explicit-distinct-batch-v1','stories':{sid:{**r['cast'],'plan_id':r['manifest']['plan_id']} for sid,r in expected.items()},'prior_used':sorted(ledger['prior_used'])}
    expected_ledger['ledger_sha256']=sha256(canon(expected_ledger)).hexdigest()
    if canon(expected_ledger)!=canon(ledger):raise ValueError('Current pinned planner disagrees with batch ledger')
    if story_id not in expected:raise ValueError('Unallocated story ID')
    # Validate EVERY story, not just selected one, so missing/changed sibling
    # files cannot be used to claim an exact full-batch reservation.
    for sid,row in expected.items():
        d=root/sid
        if d.is_symlink() or not d.is_dir():raise ValueError('Missing ordinary batch story directory')
        for f,key in (('plan.json','plan'),('shards.json','tasks'),('lab_plan_manifest.json','manifest')):
            if canon(read_record(d/f))!=canon(row[key]):raise ValueError('Current planner differs from saved '+sid+'/'+f)
    row=expected[story_id]
    return {'script':scripts[story_id],**row,'handoff':{'story_id':story_id,'ledger_sha256':receipt,'plan_id':row['manifest']['plan_id'],'actor_asset':row['cast']['asset'],'actor_sha256':row['cast']['asset_sha256']}}

def write_worker_bundle(row,output):
    """Write exact existing plan job artifacts; no rendering or workflow run."""
    dest=Path(output)
    if dest.exists() or dest.is_symlink() or not dest.parent.is_dir():raise ValueError('Use new output directory and existing parent')
    stage=Path(tempfile.mkdtemp(prefix='.nexus-handoff-',dir=dest.parent))
    try:
        (stage/'script.txt').write_text(row['script'],encoding='utf-8')
        for f,obj in (('plan.json',row['plan']),('shards.json',row['tasks']),('lab_plan_manifest.json',row['manifest']),('batch_handoff.json',row['handoff'])):
            (stage/f).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        if dest.exists() or dest.is_symlink():raise ValueError('Output appeared; refusing overwrite')
        stage.rename(dest)
    finally:
        if stage.exists():shutil.rmtree(stage)

def main(argv=None):
    p=argparse.ArgumentParser(description='Validate distinct batch and prepare one existing lab worker bundle (no render)')
    for key in ('input','batch-dir','story','ledger-sha256','output'):p.add_argument('--'+key,required=True)
    a=p.parse_args(argv)
    try:
        row=validate_handoff(_json_file(a.input),a.batch_dir,a.story,a.ledger_sha256)
        write_worker_bundle(row,a.output)
    except (ValueError,TypeError,OSError,UnicodeError) as e:p.exit(2,'Batch handoff held: '+str(e)+'\n')
    print('Validated worker plan:',row['handoff']['plan_id'],'source:',row['cast']['asset'])
    return 0
if __name__=='__main__':raise SystemExit(main())
