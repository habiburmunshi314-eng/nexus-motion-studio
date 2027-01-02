"""Only the individually CC0-licensed fictional medieval tavern GLB."""
from pathlib import Path
import hashlib, json, urllib.request, shutil
ROOT=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def provision():
 row=json.loads((ROOT/'historical_site_pin.json').read_text())
 if (row.get('slug'),row.get('path'),row.get('license'),row.get('lod'),row.get('bytes'),row.get('triangles'))!=('medieval-tavern','/models/medieval-tavern/v1/lod0.glb','CC0-1.0',0,1669356,22492) or row.get('sha256')!='eacbbf1f97fcd8111c21b5fca435f688729f4ae4ecedb7d625a4d8c7d3e01b67':raise ValueError('Unverified building provenance')
 dest=ROOT/'assets/tevy-building-candidates';dest.mkdir(parents=True,exist_ok=True)
 p=dest/'medieval-tavern.glb'
 if not p.exists():
  tmp=p.with_suffix('.part')
  with urllib.request.urlopen('https://tevy.dev'+row['path'],timeout=90) as q,tmp.open('wb') as f:shutil.copyfileobj(q,f)
  if tmp.stat().st_size!=row['bytes'] or sha(tmp)!=row['sha256']:raise ValueError('Changed source building bytes')
  tmp.replace(p)
 if p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:raise ValueError('Changed cached building bytes')
 print('Verified individual CC0 medieval tavern GLB; not a real named site.')
if __name__=='__main__':provision()
