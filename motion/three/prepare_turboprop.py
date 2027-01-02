"""Fetch the exact CC0 civilian Tevy Regional Turboprop v1 model only."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen,Request
import sys,time
URL='https://tevy.dev/models/regional-turboprop/v1/lod0.glb'
SHA='d834371b2c9a0da897fa9bf0ced0e5b0f3590953dff60d1aa07bb33ce9fd887e'
BYTES=1325728
def verify(p):
 return p.exists() and p.stat().st_size==BYTES and sha256(p.read_bytes()).hexdigest()==SHA
def prepare(p):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if verify(p):return p
 if p.exists():raise ValueError('Existing unverified asset must not be overwritten')
 for i in range(3):
  try:
   with urlopen(Request(URL,headers={'User-Agent':'NEXUS civilian 3D model verification'}),timeout=60) as r:b=r.read(BYTES+1)
   if len(b)!=BYTES or sha256(b).hexdigest()!=SHA:raise ValueError('Source pin does not match')
   tmp=p.with_suffix('.part');tmp.write_bytes(b);tmp.replace(p);return p
  except OSError:
   if i==2:raise
   time.sleep(2**i)
if __name__=='__main__':
 p=prepare(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'assets'/'regional-turboprop.glb')
 print(p,sha256(p.read_bytes()).hexdigest())
