"""Dormant lab only. Generate exact expanded plan and all hash-checked source maps."""
from pathlib import Path
import argparse, hashlib, json, sys

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--work',type=Path,required=True);ap.add_argument('--seed',type=int,default=2141);a=ap.parse_args()
 if not 0<=a.seed<2**32:raise ValueError('Invalid seed')
 base=Path(__file__).resolve().parent.parent
 root=a.work.resolve();cwd=Path.cwd().resolve()
 if not root.is_relative_to(cwd) or root.exists() or a.work.is_symlink() or not root.parent.is_dir():raise ValueError('Need new isolated output inside cwd')
 pins={'history_density_lab/density_infill.py':'4daa9ecef02222c7bd9f358bf382c2e90f6f8edab22353625b1ab15c6cf547f7','history_data_lab/prepare_materials.py':'583291d446ff6810e78944a0a28758fe2ec8710f04f4db6d226bed10dd1cd411','history_data_lab/source_guard.py':'97fe27913dd18e7f43906e99887994737e9ee6545782df9373a0c60d838ec148','history_data_lab/plan_history.py':'742e6e67824233597380eb740fb92dbde1b5f77bce889bf8dc64e67771afd239','history_facade_data_lab/facade_data.py':'a0689655ea7130d1afa9e4f87dbd1a1ff5d823efff40a2979f1fcf33cf124461'}
 for p,h in pins.items():
  q=base/p
  if q.is_symlink() or hashlib.sha256(q.read_bytes()).hexdigest()!=h:raise ValueError('Changed exact source '+p)
 sys.path.insert(0,str(base/'history_density_lab'));import density_infill
 planner,facade=density_infill.bind_labs()
 import prepare_materials
 d=density_infill.infill(planner.make(a.seed))
 if d['status']!='PASS_DATA_DENSITY':raise ValueError('Hold density gate')
 plan=d['plan'];f=facade.compile_plan(plan,a.seed)
 if f['metrics']!=d['metrics']:raise ValueError('Facade proof mismatch')
 root.mkdir();meta=prepare_materials.generate(root/'maps')
 data={'plan':plan,'facade':f,'density':{k:d[k] for k in ('seed','after','route')},'materials':meta}
 (root/'native_input.json').write_text(json.dumps(data))
if __name__=='__main__':main()
