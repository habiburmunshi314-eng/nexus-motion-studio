"""Provision only pinned MIT fantasy lagoon geometry and water components.
The source brand, loader, sounds and app are intentionally not imported."""
from pathlib import Path
import subprocess,hashlib,shutil,os,tempfile
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'vendor'/'water-world'
PIN='4be5224ef6499d76f15793216e5f34e3921a02bd'
FILES={'LICENSE': 'b0e0e711c04aac69e316e9c79a3119b722dc7d65e129990cdbe7a35dea6fec8b', 'package.json': '864c7429380a73fdeb06b4162c086e61d311a21896842d3c2c6fc41c345f6ef9', 'package-lock.json': '6bcea8db3215290627023f766a16b5504175e4c9839e25df003f7a4addfb5095', 'src/waves.js': 'f66b38161b39189a12e5b85a297ad5b2423a65b2081b8782682dfe9095eb48cf', 'src/sky.js': 'ffbb16170375a8f06758eb2d62147ff7e2c65bbc70f03ff2ad4f56f279e0f9d7', 'src/sea.js': 'de767acb7c0cb227f983b34d53d0437d0a033a1b6a0e0801d325353944dc87a3', 'src/world.js': '6dea2227aec06e904bd16f8f771a5c2decec39db7dc4ab3f581b6a94752e72bf', 'src/stone.js': '341fbdb52c008ef9844b1f8e23a1a829e543158c6ab19040dcf68d5280d8cb13', 'src/life.js': '44fe7d6e54edffd2b31d73c58577aee957fe3d336e6144c0de68b67e72350718', 'src/post.js': '71349dcb7db34b75d855e633e5fd88599fbe68714471f242c0b8bce1c799a4c0', 'src/clouds3d.js': '8801a8dd92f0fea71a6eb0090d37ea4e45274e7038d5c5a2b9b0b8a75f075c49', 'src/layout.json': 'c8afc3175471102a3e8724de7f0c4001002211ed59d7c2e1ab284916efd87bb6', 'public/models/world.glb': 'dbd8756c35a0c159a957063a6539af71b4bfb6828dc69a3d88c36c8239003808', 'public/models/world.json': 'bf7944a71e8a741d94a1216caa29d3920dd926b9ab409e1ee73077f75198c2eb', 'public/models/world_lm.webp': 'af1baf9d5f65c6704f3b1cbc2a206a6f3af8310c59a97b7450e507cc9709a0cb'}
def run(*a,**kw):subprocess.run(a,cwd=SRC,check=True,**kw)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def provision():
 if not (SRC/'.git').is_dir():
  SRC.mkdir(parents=True,exist_ok=True);run('git','init','-q');run('git','remote','add','origin','https://github.com/iamtechartist/water-world.git')
  run('git','fetch','--filter=blob:none','--depth=1','origin',PIN)
  run('git','sparse-checkout','init','--no-cone');run('git','sparse-checkout','set','--no-cone',*['/'+f for f in FILES]);run('git','checkout','--detach','FETCH_HEAD')
 if subprocess.check_output(['git','rev-parse','HEAD'],cwd=SRC,text=True).strip()!=PIN:raise ValueError('Wrong source pin')
 for name,sha in FILES.items():
  if digest(SRC/name)!=sha:raise ValueError('Unexpected source or licensed model bytes: '+name)
 run('npm','ci','--cache',os.path.join(tempfile.gettempdir(),'nexus-water-world-npm'),'--ignore-scripts','--no-audit','--no-fund')
 for f in ('water_world_scene.html','water_world_scene.mjs'):shutil.copyfile(ROOT/f,SRC/f)
 print('Pinned MIT lagoon geometry and source-only fixed-clock water renderer; original audio and logos excluded.')
if __name__=='__main__':provision()
