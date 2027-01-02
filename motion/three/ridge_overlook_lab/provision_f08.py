"""Selective exact read-only pinned asset extraction; no source changes."""
from pathlib import Path
import sys,zipfile
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root))
import prepare_rocketbox as p
asset=root/'ridge_overlook_lab'/'assets';cache=asset/'cache'
asset.mkdir(exist_ok=True);cache.mkdir(exist_ok=True)
m=p.PINS['models']['Female_Adult_08'];a=p.PINS['animations']['female']
if not p.valid(asset/m['file'],m):
    with p.RemoteRange(p.PINS['archives']['rocketbox-threejs-mid.zip']) as r:
        with zipfile.ZipFile(r) as z:p.extract_verified(z,[m],asset)
        print('selective model bytes',r.transferred)
p.prepare_group('rocketbox-threejs-animations.zip',[a],asset,cache)
assert all(p.valid(asset/x['file'],x) for x in (m,a))
print([(x['file'],x['sha256'],p.valid(asset/x['file'],x)) for x in (m,a)])
