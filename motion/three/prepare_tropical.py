"""Provision only exact pinned official CC0 botanical GLBs; no external art."""
from pathlib import Path
import hashlib,json,urllib.request,shutil,struct
ROOT=Path(__file__).resolve().parent
ALLOWED={'bamboo-clump':[2],'banana-plant':[1],'long-hanging-vine':[1],'split-leaf-monstera':[1],'strangler-fig':[1,2],'tree-fern':[1,2]}
def verify(p,r):
 if p.stat().st_size!=r['bytes']:return False
 b=p.read_bytes()
 if hashlib.sha256(b).hexdigest()!=r['sha256']:return False
 if b[:4]!=b'glTF' or len(b)<20:return False
 n=struct.unpack_from('<I',b,12)[0]
 j=json.loads(b[20:20+n])
 return j.get('asset',{}).get('copyright')=='CC0 1.0, https://tevy.dev' and not j.get('animations')
def provision():
 rows=json.loads((ROOT/'tropical_pins.json').read_text())
 expected={(s,l) for s,levels in ALLOWED.items() for l in levels}
 if len(rows)!=len(expected) or {(r.get('slug'),r.get('lod')) for r in rows}!=expected:raise ValueError('Unexpected tropical asset list')
 dest=ROOT/'assets'/'tropical';dest.mkdir(parents=True,exist_ok=True)
 for r in rows:
  s,l=r['slug'],r['lod'];name=f'{s}-lod{l}.glb';path=f'/models/{s}/v1/lod{l}.glb'
  if r['file']!=name or r['path']!=path or r['license']!='CC0-1.0' or not 1000<r['bytes']<2_000_000 or len(r['sha256'])!=64 or any(c not in '0123456789abcdef' for c in r['sha256']):raise ValueError('Unexpected tropical provenance')
  p=dest/name
  if not p.exists():
   tmp=p.with_suffix('.part')
   with urllib.request.urlopen('https://tevy.dev'+path,timeout=90) as q,tmp.open('wb') as f:shutil.copyfileobj(q,f)
   if not verify(tmp,r):raise ValueError('Unexpected tropical source bytes')
   tmp.replace(p)
  if not verify(p,r):raise ValueError('Cached tropical model mismatch')
 print('Verified all 8 exact CC0 GLBs (6 species, metadata and hashes).')
if __name__=='__main__':provision()
