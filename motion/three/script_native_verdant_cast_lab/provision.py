from pathlib import Path
import sys,zipfile,hashlib
root=Path('../../nexus_motion_quality/motion/three').resolve()
sys.path.insert(0,str(root));import prepare_rocketbox as p
asset=Path('assets');cache=Path('cache');asset.mkdir(exist_ok=True);cache.mkdir(exist_ok=True)
model=p.PINS['models']['Male_Adult_04'];anim=p.PINS['animations']['male']
if not p.valid(asset/model['file'],model):
 with p.RemoteRange(p.PINS['archives']['rocketbox-threejs-mid.zip']) as r:
  with zipfile.ZipFile(r) as z:p.extract_verified(z,[model],asset)
  print('model selective archive bytes',r.transferred,flush=True)
p.prepare_group('rocketbox-threejs-animations.zip',[anim],asset,cache)
print('verified',[(x['file'],x['sha256']) for x in [model,anim] if p.valid(asset/x['file'],x)],flush=True)
