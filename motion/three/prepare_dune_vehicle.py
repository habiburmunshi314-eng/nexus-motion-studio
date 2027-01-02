"""Pinned public-domain civilian sandrail geometry and dynamics only."""
from pathlib import Path
import subprocess
from prepare_dunes import SRC,PIN,digest,provision as dunes
FILES={'public/js/vehicle-physics.js':'5949b92d64053d687142e245479dd1aa7419f2b0966fdf650dcdd09b436ae5ca',
       'public/js/sand-tracks.js':'db7afac5e10e83758305dfd484080c820428fc55c263794510d94b8f294fbf3b',
       'public/js/sandrail-model.js':'2319f7c70f821c2fea06254fc500140fbec5ae26d0d345bc4fb20fe1220bebde'}
def provision():
 dunes()
 if subprocess.check_output(['git','rev-parse','HEAD'],cwd=SRC,text=True).strip()!=PIN:raise ValueError('Unexpected pinned dunes source')
 subprocess.run(['git','sparse-checkout','set','--no-cone','/UNLICENSE','/public/js/terrain-data.js',*['/'+f for f in FILES]],cwd=SRC,check=True)
 for name,sha in FILES.items():
  if digest(SRC/name)!=sha:raise ValueError('Source mismatch: '+name)
 print('Verified source-only civilian vehicle geometry, four wheel suspension and 1000Hz dynamics; no network, game audio, DEM, or imported riders.')
if __name__=='__main__':provision()
