"""Exact pinned official CC0 Tevy autumn models only, no bundled media."""
from pathlib import Path
import hashlib,json,urllib.request,os,time
ROOT=Path(__file__).resolve().parent
P=json.loads((ROOT/'autumn_pins.json').read_text())
assert (P['source'],P['version'],P['license'])==('https://tevy.dev/models/sugar-maple',1,'CC0-1.0')
EXPECTED={0:(3342772,'d547bb9c13356e0fa67bbc7e1a344b602d43aabe8afe93f7adfbffd74179449d'),2:(712964,'9fb13ffb72b026e824dc747a6d49bf6a842450404b06a78fd9df05c4e965128b')}
assert {r['lod']:(r['bytes'],r['sha256']) for r in P['models']}==EXPECTED
D=ROOT/'assets'/'autumn-maple';D.mkdir(parents=True,exist_ok=True)
def exact(p,r):return p.is_file() and p.stat().st_size==r['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
for r in P['models']:
 assert r['url']==f'https://tevy.dev/models/sugar-maple/v1/lod{r["lod"]}.glb'
 p=D/f'maple-lod{r["lod"]}.glb';tmp=p.with_suffix('.part')
 if exact(p,r):continue
 if p.exists():raise ValueError('Existing autumn GLB mismatch')
 for attempt in range(3):
  try:
   req=urllib.request.Request(r['url'],headers={'User-Agent':'NEXUS-autumn/1'})
   with urllib.request.urlopen(req,timeout=90) as src,tmp.open('wb') as out:
    n=0
    while chunk:=src.read(65536):
     n+=len(chunk)
     if n>r['bytes']:raise ValueError('Oversized maple GLB')
     out.write(chunk)
   if not exact(tmp,r):raise ValueError('Unpinned maple contents')
   os.replace(tmp,p);break
  except Exception:
   tmp.unlink(missing_ok=True)
   if attempt==2:raise
   time.sleep(2**attempt)
 print('Prepared exact Tevy autumn maple',p.name)
