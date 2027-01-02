"""Download only pinned CC0 wooden-footbridge source bytes for bridge subtype."""
from pathlib import Path
import urllib.request,hashlib
ROOT=Path(__file__).resolve().parent
URL='https://tevy.dev/models/wooden-footbridge/v1/lod0.glb'
SHA='db29a777f138da421350b15dfb3fbbcaa95c24e8a6650ab0837475ac152c5359'
SIZE=964532
def prepare():
 p=ROOT/'assets'/'tevy'/'wooden-footbridge-lod0.glb'
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():data=p.read_bytes()
 else:
  with urllib.request.urlopen(URL,timeout=60) as r:
   if r.geturl()!=URL:raise ValueError('Changed bridge source URL')
   data=r.read(SIZE+1)
 if len(data)!=SIZE or hashlib.sha256(data).hexdigest()!=SHA:raise ValueError('Changed CC0 bridge source bytes')
 if not p.exists():tmp=p.with_suffix('.tmp');tmp.write_bytes(data);tmp.replace(p)
 return p
if __name__=='__main__':prepare()
