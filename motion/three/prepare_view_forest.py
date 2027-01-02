"""Opt-in audited source-only provisioner; no demo media or data downloads.
Run existing NEXUS prepare_quality first for exact Three.js/npm closure.
"""
from pathlib import Path
import subprocess, hashlib, json
ROOT = Path(__file__).resolve().parent
DST = ROOT / 'vendor' / 'proc-tree'
PIN = 'cd8dfc89f6025c0b14b83dc206132b7f8542a41c'
REPO = 'https://github.com/SamG-Coder/ProcThreeTree.git'
VERIFY = {
 'LICENSE':'cfcd38f2533f467fdcd028305579fedf89aef84331efe7a14b43246377a395b9',
 'src/studies/NOTICE.md':'892861d394bf1c40a73fa8fccee09d7a24c06e857395f88a3a1b1305eb5142b8',
 'package.json':'cc41ecb1f24f5edc7f0c61c8d323dc2bbee8ed6cf1a57e4239c26603ad2ead97'
}
def run(args):
 subprocess.run(['git','-C',str(DST),*args],check=True)
def output(args):
 return subprocess.check_output(['git','-C',str(DST),*args],text=True).strip()
def provision():
 if not DST.exists():
  DST.mkdir(parents=True)
  run(['init','-q']);run(['remote','add','origin',REPO])
  run(['fetch','--depth=1','--filter=blob:none','origin',PIN])
  run(['sparse-checkout','init','--cone']);run(['sparse-checkout','set','src','docs/phenology'])
  run(['checkout','--detach','FETCH_HEAD'])
 if output(['rev-parse','HEAD'])!=PIN or output(['status','--porcelain']):raise ValueError('Proc source revision or local modifications differ')
 for file,digest in VERIFY.items():
  if hashlib.sha256((DST/file).read_bytes()).hexdigest()!=digest:raise ValueError('Changed source/license '+file)
 p=json.loads((ROOT/'vendor'/'node_modules'/'three'/'package.json').read_text())
 if p['version']!='0.187.0':raise ValueError('Three.js version differs')
 print('Pinned procedural plant source and licenses verified: '+PIN)
if __name__=='__main__':provision()
