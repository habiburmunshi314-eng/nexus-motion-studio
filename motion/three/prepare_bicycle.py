"""Provision only exact licensed civilian cyclist, bicycle and scenery assets."""
from pathlib import Path
import json,hashlib,urllib.request,time,sys,concurrent.futures
ROOT=Path(__file__).resolve().parent
PINS=json.loads((ROOT/'bicycle_pins.json').read_text())
EXPECTED={'cyclist','road-bicycle','european-beech'}
def verify(p,r):
 return p.exists() and p.stat().st_size==r['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
def prepare(dest):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
 if set(PINS)!=EXPECTED:raise ValueError('Unexpected cycling source set')
 def fetch(item):
  name,r=item
  if not r['license']=='CC0-1.0' or not isinstance(r['version'],int) or r['lod'] not in (0,1,2) or not 1000<r['bytes']<4_000_000 or len(r['sha256'])!=64:raise ValueError('Unexpected licensed set pin')
  p=dest/(name+'.glb')
  if verify(p,r):return
  if p.exists():raise ValueError('Existing unverified asset '+name)
  url=f'https://tevy.dev/models/{name}/v{r["version"]}/lod{r["lod"]}.glb'
  for i in range(3):
   try:
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NEXUS verified civilian assets'}),timeout=90) as resp:b=resp.read(r['bytes']+1)
    if len(b)!=r['bytes'] or hashlib.sha256(b).hexdigest()!=r['sha256']:raise ValueError('Changed model bytes '+name)
    part=p.with_suffix('.part');part.write_bytes(b);part.replace(p);return
   except OSError:
    if i==2:raise
    time.sleep(2**i)
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:list(ex.map(fetch,[(n,r)for n,r in PINS.items() if n!='european-beech']))
 print('Verified both exact CC0 cyclist/bicycle GLBs; shared forest kit separately verifies the pinned tree/fern set')
if __name__=='__main__':prepare(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'assets'/'bicycle')
