"""Provision only audited public-domain dune math and four CC0 sand maps."""
from pathlib import Path
import subprocess,hashlib,urllib.request,shutil,sys
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'vendor/dunes-terrain'
PIN='ab699f7157ce485c1091fe1306e96e377849e9e3'
SOURCE_SHA='fcc35f7a7ae0f98a260e86687bda2a7fcacc547b379d8de7808af432de8ebdb3'
LICENSE_SHA='b5065838cbac452dfc855ba6e6e031481ad2c68406f70d21ead9321374653e6c'
MAPS={
'aerial_beach_01_diff_1k.jpg':'5b849983d08fda1c6d28b95b55851c2227697598721b25ff2b85e57cf8b04fc4',
'aerial_beach_01_nor_gl_1k.jpg':'0133712fbe5de7389948150a6900a687707b93df4e6652b531b6e317b49737b3',
'aerial_beach_01_rough_1k.jpg':'1c5ed28fc47821fea601da5f8793462fc1aebe009ea72c272b9c32ce5eb27ccf',
'sand_03_nor_gl_1k.jpg':'1bde5f49ea78f94bcad73592696bf3949711c4ac197133b710c0c8521b6e996b'}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(*args):subprocess.run(args,cwd=SRC,check=True)
def provision(cache=None):
 if not (SRC/'.git').is_dir():
  SRC.mkdir(parents=True,exist_ok=True);run('git','init','-q');run('git','remote','add','origin','https://github.com/TrentSterling/dunes.git')
  run('git','fetch','--filter=blob:none','--depth=1','origin',PIN)
  run('git','sparse-checkout','init','--no-cone');run('git','sparse-checkout','set','--no-cone','/UNLICENSE','/public/js/terrain-data.js');run('git','checkout','--detach','FETCH_HEAD')
 if subprocess.check_output(['git','rev-parse','HEAD'],cwd=SRC,text=True).strip()!=PIN or digest(SRC/'UNLICENSE')!=LICENSE_SHA or digest(SRC/'public/js/terrain-data.js')!=SOURCE_SHA:raise ValueError('Unexpected public-domain source identity')
 dest=ROOT/'assets/dune';dest.mkdir(parents=True,exist_ok=True)
 for name,sha in MAPS.items():
  d=dest/name
  if not d.exists():
   tmp=d.with_suffix('.part')
   if cache and (cache/name).is_file():shutil.copyfile(cache/name,tmp)
   else:
    asset='aerial_beach_01' if name.startswith('aerial') else 'sand_03'
    url=f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{asset}/{name}'
    with urllib.request.urlopen(url,timeout=90) as r,tmp.open('wb') as f:shutil.copyfileobj(r,f)
   if digest(tmp)!=sha:raise ValueError('Unexpected CC0 sand map hash: '+name)
   tmp.replace(d)
  if digest(d)!=sha:raise ValueError('Cached CC0 sand map mismatch')
 print('Verified one public-domain terrain source and four CC0 sand maps. No DEM, game, models or audio.')
if __name__=='__main__':provision(Path(sys.argv[1]) if len(sys.argv)>1 else None)
