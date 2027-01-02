"""Verify dormant source/license pins and exact fresh-plan proof, no raster."""
from pathlib import Path
import argparse,hashlib,json
ROOT=Path(__file__).resolve().parent
PIN='0a47594af8a4c1ae63e14e32245e1d629a318f97bc884b76f2bb1485cc0fa730'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_manifest(path=ROOT/'source_manifest.json'):
 if path.is_symlink() or sha(path)!=PIN:raise ValueError('Manifest tampered')
 return json.loads(path.read_text())
def verify(input_path,proof_path):
 m=verify_manifest()
 for n,h in m['localSources'].items():
  p=ROOT/n
  if p.is_symlink() or sha(p)!=h:raise ValueError('Changed local source '+n)
 if sha(input_path)!=m['freshDataSHA'] or sha(proof_path)!=m['proofLogSHA']:raise ValueError('Changed actual fresh data/proof')
 d=json.loads(input_path.read_text())
 if d['plan']['seed']!=2142 or d['densityStatus']!='PASS_DATA_DENSITY':raise ValueError('Unexpected fresh plan')
 return True
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--input',type=Path,required=True);a.add_argument('--proof',type=Path,required=True);p=a.parse_args();verify(p.input,p.proof);print('Exact source, license, fresh data and proof guard PASS. No raster.')
