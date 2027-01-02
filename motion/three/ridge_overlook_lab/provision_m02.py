"""Read the exact pinned publisher index, selectively extract one candidate.
No full mid archive fallback. Source-only and not assigned to any production cast."""
from pathlib import Path
import sys, zipfile, json, hashlib
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root))
import prepare_rocketbox as p
lab=root/'ridge_overlook_lab'; asset=lab/'assets';cache=asset/'cache'
candidate=json.loads((lab/'m02_source_pin.json').read_text())
idx=p.verified_archive(cache,'index.json',p.PINS['archives']['index.json'])
assert hashlib.sha256(idx.read_bytes()).hexdigest()==candidate['index_sha256']
index=json.loads(idx.read_text());r=next(a for a in index['avatars'] if a['id']==candidate['avatar_id'])
assert r['levels']['mid']==candidate['model'] and r['gender']=='male' and r['age']=='adult' and r['profession'] is None
a=next(x for x in index['animations']['files'] if x.get('skeleton')=='male')
assert a==candidate['animation']
for name,h in [('MICROSOFT-ROCKETBOX-MIT.md',p.PINS['source']['upstreamLicenseSha256']),('ROCKETBOX-THREEJS-MIT.md',p.PINS['source']['loaderLicenseSha256']),('ROCKETBOX-CREDITS.md','05fc20126f73a3e03b963d53265854d0675213a65f02608d100cdcc1888f9d32')]:
    assert hashlib.sha256((root/'notice'/name).read_bytes()).hexdigest()==h
m=candidate['model']
if not p.valid(asset/m['file'],m):
    with p.RemoteRange(p.PINS['archives']['rocketbox-threejs-mid.zip']) as z:
        with zipfile.ZipFile(z) as f:p.extract_verified(f,[m],asset)
        print('selective model bytes',z.transferred,flush=True)
p.prepare_group('rocketbox-threejs-animations.zip',[a],asset,cache)
assert all(p.valid(asset/x['file'],x) for x in (m,a))
print([(x['file'],x['sha256'],p.valid(asset/x['file'],x)) for x in (m,a)],flush=True)
