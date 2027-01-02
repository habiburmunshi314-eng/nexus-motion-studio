"""Pinned source-only procedural space library. No studio, gallery assets or sound."""
from pathlib import Path
import json,hashlib,subprocess
from prepare_humans import checkout
ROOT=Path(__file__).resolve().parent
DEST=ROOT/'vendor'/'procedural-planets'
PIN='ee0f50efeb710f6b90e0cb3f3049e4011de30815'
FFLATE_HASH='b7ca4450b19559a1d50eb381adcee94b82449674be4cd17789d9beba7e6122a1'
def provision():
    checkout(DEST,'https://github.com/ZyFou/ProceduralPlanets.git',PIN,['src/engine','src/paint','src/sim'])
    license=(DEST/'LICENSE').read_text()
    if 'MIT License' not in license or 'Copyright (c) 2026 ZyFou' not in license:raise ValueError('Unexpected planet license')
    if json.loads((DEST/'package.json').read_text())['version']!='0.7.0':raise ValueError('Unexpected source library version')
    deps=DEST/'nexus_vendor';deps.mkdir(exist_ok=True)
    subprocess.run(['npm','--cache',str(ROOT/'vendor'/'.npm-cache'),'--prefix',str(deps),'install','--ignore-scripts','--no-audit','--no-fund','--save-exact','fflate@0.8.3'],check=True)
    fflate=deps/'node_modules'/'fflate'
    if hashlib.sha256((fflate/'esm/browser.js').read_bytes()).hexdigest()!=FFLATE_HASH:raise ValueError('fflate browser module integrity mismatch')
    if 'MIT License' not in (fflate/'LICENSE').read_text():raise ValueError('Unexpected fflate license')
    print('Source planet engine, MIT licenses and dependency hash verified; no studio/API/media.')
if __name__=='__main__':provision()
