"""Provision only pinned, audited code and CC0 surfaces; no account secrets."""
from pathlib import Path
import subprocess, hashlib, json, urllib.request
ROOT=Path(__file__).resolve().parent
VENDOR=ROOT/'vendor'
ASSETS=ROOT/'assets'
PINS={
 'WeedsJS':('https://github.com/maxliebscher/WeedsJS.git','2a9836fba9e8be45bd064ad9009c32b55ae77c96'),
 'rocks':('https://github.com/maxliebscher/threejs-procedural-rocks-cliffs.git','94629eade34721599755b22243a5b3766f59fa98'),
 'roamwright':('https://github.com/enestaylan/roamwright.git','06a78a1dc144cd92204f5bc1b5b59cbe6f55ec92'),
}
def run(args,cwd=None):
 subprocess.run(args,cwd=cwd,check=True)
def provision():
 VENDOR.mkdir(exist_ok=True);ASSETS.mkdir(exist_ok=True)
 for name,(repo,commit) in PINS.items():
  dst=VENDOR/name
  if not dst.exists():
   dst.mkdir();run(['git','init','-q'],dst);run(['git','remote','add','origin',repo],dst)
   run(['git','fetch','--filter=blob:none','--depth=1','origin',commit],dst)
   run(['git','sparse-checkout','init','--cone'],dst)
   wanted=['geometry','math','motion','rendering','runtime','licenses'] if name=='roamwright' else ['src']
   run(['git','sparse-checkout','set',*wanted],dst)
   run(['git','checkout','--detach','FETCH_HEAD'],dst)
  actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=dst,text=True).strip()
  if actual!=commit:raise ValueError(f'Source revision mismatch: {name}')
  if not (dst/'LICENSE').is_file():raise ValueError(f'Missing license: {name}')
 run(['npm','--cache',str(VENDOR/'.npm-cache'),'install','--ignore-scripts','--no-audit','--no-fund','--save-exact','three@0.187.0','cannon-es@0.20.0'],VENDOR)
 actual=json.loads((VENDOR/'node_modules/three/package.json').read_text())['version']
 if actual!='0.187.0':raise ValueError('Three version mismatch')
 if json.loads((VENDOR/'node_modules/cannon-es/package.json').read_text())['version']!='0.20.0':raise ValueError('cannon-es version mismatch')
 for row in json.loads((ROOT/'surface_provenance.json').read_text()):
  name=row['file'];dst=ASSETS/name
  if Path(name).name!=name or not name.endswith('.jpg') or row['license']!='CC0' or not row['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/'):raise ValueError('Invalid audited asset row')
  if not dst.exists():
   req=urllib.request.Request(row['url'],headers={'User-Agent':'NEXUS-Quality-Lab/1.0'})
   with urllib.request.urlopen(req,timeout=90) as response:
    data=response.read(12_000_001)
   if len(data)>12_000_000 or hashlib.sha256(data).hexdigest()!=row['sha256']:raise ValueError(f'Surface hash mismatch: {name}')
   dst.write_bytes(data)
  if hashlib.sha256(dst.read_bytes()).hexdigest()!=row['sha256']:raise ValueError(f'Surface hash mismatch: {name}')
 print('Verified 3 pinned source repositories, Three.js 0.187.0 and 15 CC0 texture maps.')
if __name__=='__main__':provision()
