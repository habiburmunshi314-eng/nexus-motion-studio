"""Optional Jungle Trail lab provisioner. No audio, external art or score."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parent
DST=ROOT/'vendor/jungle-trail'
PIN='89820b205d515dbbc1fc084b532d5d7e289ab5b1'
def run(args,cwd=None):
 subprocess.run(args,cwd=cwd,check=True)
def provision():
 DST.parent.mkdir(exist_ok=True)
 if not DST.exists():
  DST.mkdir();run(['git','init','-q'],DST);run(['git','remote','add','origin','https://github.com/StarKnightt/jungle-trail.git'],DST)
  run(['git','fetch','--filter=blob:none','--depth=1','origin',PIN],DST)
  run(['git','sparse-checkout','init','--cone'],DST)
  run(['git','sparse-checkout','set','src/gfx','src/mobile','src/player','src/render','src/world'],DST)
  run(['git','checkout','--detach','FETCH_HEAD'],DST)
 if subprocess.check_output(['git','rev-parse','HEAD'],cwd=DST,text=True).strip()!=PIN:raise ValueError('Jungle source mismatch')
 marker=DST/'.nexus-render-only'
 if not marker.exists():
  run([sys.executable,str(ROOT/'jungle_seed_patch.py'),str(DST)])
  marker.write_text(PIN)
 elif marker.read_text()!=PIN:raise ValueError('Jungle patch marker mismatch')
 run(['npm','--cache',str(DST.parent/'.npm-cache'),'install','--ignore-scripts','--omit=dev','--no-audit','--no-fund','--save-exact','three@0.170.0'],DST)
 (DST/'nexus-film.html').write_text('''<!doctype html><meta charset="utf-8"><style>html,body{margin:0;overflow:hidden;background:#111}canvas{display:block}</style><script type="importmap">{"imports":{"three":"./node_modules/three/build/three.module.js","three/addons/":"./node_modules/three/examples/jsm/"}}</script><canvas id="view"></canvas><div id="boot"></div><script type="module" src="./src/main.js"></script>''')
 print('Jungle lab ready; pin:',PIN)
if __name__=='__main__':provision()
