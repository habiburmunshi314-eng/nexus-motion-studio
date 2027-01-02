"""Optional MIT Bay Ride source-film candidate; no audio/score or unlicensed media."""
from pathlib import Path
import subprocess,hashlib
ROOT=Path(__file__).resolve().parent
DEST=ROOT/'vendor'/'bay-ride'
PIN='c4e8c601c2d1ccdae6486ddcf7f0f456b0e3016e'
def run(*a,cwd=DEST):subprocess.run(a,cwd=cwd,check=True)
AUDIO='''export class RideAudio {
 readonly state="disabled"; readonly muted=true; readonly music=false;
 start(){} unlock(){return Promise.resolve()} bindKeys(){} musicKey(){}
 boatSlap(..._:unknown[]){} footstep(..._:unknown[]){} setBoatSpeed(..._:unknown[]){}
 setBoatThrottle(..._:unknown[]){} setInBoat(..._:unknown[]){} setMotion(..._:unknown[]){}
 setNearPier(..._:unknown[]){} setOpenWater(..._:unknown[]){} setShore(..._:unknown[]){}
 setTimeOfDay(..._:unknown[]){} update(..._:unknown[]){}
}
'''
# Only the two non-audio cue/query modules are required for scenery rendering.
FILES=['/LICENSE','/package.json','/pnpm-lock.yaml','/index.html','/vite.config.ts','/tsconfig.json','/src/main.ts','/src/loader.ts','/src/platform.ts','/src/vite-env.d.ts','/public/models/heroine.glb']+['/src/'+x+'/' for x in ['boat','capture','core','flora','life','render','rider','ui','water','world']]+['/src/sound/listener.ts','/src/sound/cues.ts']
def provision():
    DEST.mkdir(parents=True,exist_ok=True)
    if not (DEST/'.git').exists():
        run('git','init','-q');run('git','remote','add','origin','https://github.com/StarKnightt/bay-ride.git')
        run('git','fetch','--filter=blob:none','--depth=1','origin',PIN)
        run('git','sparse-checkout','init','--no-cone')
        run('git','sparse-checkout','set','--no-cone',*FILES)
        run('git','checkout','--detach','FETCH_HEAD')
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=DEST,text=True).strip()!=PIN:raise ValueError('Source revision mismatch')
    license=(DEST/'LICENSE').read_text()
    if 'MIT License' not in license or 'Copyright (c) 2026 Prasenjit' not in license:raise ValueError('Missing expected source license')
    patch=ROOT/'bay_film.patch';stamp=hashlib.sha256(patch.read_bytes()).hexdigest();marker=DEST/'.nexus-film'
    if not marker.exists():
        run('git','apply','--check',str(patch));run('git','apply',str(patch));(DEST/'src/audio.ts').write_text(AUDIO);marker.write_text(stamp)
    elif marker.read_text()!=stamp or (DEST/'src/audio.ts').read_text()!=AUDIO:raise ValueError('Patch mismatch')
    if hashlib.sha256((DEST/'src/main.ts').read_bytes()).hexdigest()!='bb99ef94d67037d718af5f8ace41a940f7cf97fa641b02276cab717daea7d05d':raise ValueError('Patched source byte identity changed')
    if (DEST/'src/sound/music.ts').exists():raise ValueError('Unexpected source score module')
    run('pnpm','install','--frozen-lockfile','--ignore-scripts','--store-dir',str(ROOT/'vendor'/'.pnpm-store'))
    print('Bay source verified, score not provisioned; audio disabled.')
if __name__=='__main__':provision()
