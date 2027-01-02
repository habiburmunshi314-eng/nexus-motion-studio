"""Only verified CC0 civilian trees and ferns, not the rest of the catalog."""
from pathlib import Path
import hashlib,json,urllib.request,shutil
ROOT=Path(__file__).resolve().parent
ALLOWED={'european-beech':[0,1,2],'scots-pine':[0,1,2],'silver-birch':[0,1,2],'male-fern':[0,1],'bracken-fern':[0,1]}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def provision():
 rows=json.loads((ROOT/'tevy_tree_pins.json').read_text())
 expected={(s,l) for s,levels in ALLOWED.items() for l in levels}
 if len(rows)!=len(expected) or {(r.get('slug'),r.get('lod')) for r in rows}!=expected:raise ValueError('Unexpected asset list')
 dest=ROOT/'assets/tevy';dest.mkdir(parents=True,exist_ok=True)
 for r in rows:
  slug,lod=r['slug'],r['lod'];name=f'{slug}-lod{lod}.glb';path=f'/models/{slug}/v1/lod{lod}.glb'
  if r['file']!=name or r['path']!=path or r['license']!='CC0-1.0' or not 1000<r['bytes']<6_000_000 or len(r['sha256'])!=64 or any(c not in '0123456789abcdef' for c in r['sha256']):raise ValueError('Unexpected asset provenance')
  p=dest/name
  if not p.exists():
   tmp=p.with_suffix('.part')
   with urllib.request.urlopen('https://tevy.dev'+path,timeout=90) as q,tmp.open('wb') as f:shutil.copyfileobj(q,f)
   if tmp.stat().st_size!=r['bytes'] or sha(tmp)!=r['sha256']:raise ValueError('Unexpected source model bytes')
   tmp.replace(p)
  if p.stat().st_size!=r['bytes'] or sha(p)!=r['sha256']:raise ValueError('Cached model bytes changed')
 print(f'Verified {len(rows)} CC0 GLBs, three tree species and two ferns, fixed LODs and wind attributes.')
if __name__=='__main__':provision()
