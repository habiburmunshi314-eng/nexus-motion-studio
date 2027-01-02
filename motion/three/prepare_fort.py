"""Source-only pinned Poly Haven CC0 scan provisioning; no committed media."""
import hashlib,json,re,time,urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent
PIN_SHA='f35b5f7d5c7c5b1534ffde41e341c6c39f1e3b3b5ab3c3fed4829b143ed55247'
def sha(data):return hashlib.sha256(data).hexdigest()
def prepare():
 raw=(ROOT/'fort_pins.json').read_bytes()
 if sha(raw)!=PIN_SHA:raise ValueError('Changed exact scan manifest')
 pins=json.loads(raw)
 if len(pins)!=11:raise ValueError('Invalid scan pin count')
 def fetch(r):
  if r['license']!='CC0-1.0' or r['slug']!='modular_fort_01' or '..' in r['file'] or Path(r['file']).is_absolute() or not re.match(r'^https://dl\.polyhaven\.org/file/ph-assets/Models/',r['url']):raise ValueError('Unapproved scan pin')
  dst=ROOT/'assets'/'fort_courtyard'/r['slug']/r['file'];dst.parent.mkdir(parents=True,exist_ok=True)
  def check(data):
   if len(data)!=r['bytes'] or sha(data)!=r['sha256'] or hashlib.md5(data).hexdigest()!=r['md5']:raise ValueError('Exact CC0 scan mismatch '+r['file'])
  if dst.exists():check(dst.read_bytes());return
  for attempt in range(3):
   try:
    with urllib.request.urlopen(urllib.request.Request(r['url'],headers={'User-Agent':'NexusStudio/1.0 source-only CC0 download'}),timeout=50) as resp:
     if not resp.geturl().startswith('https://dl.polyhaven.org/'):raise ValueError('Unexpected scan redirect')
     data=resp.read(r['bytes']+1)
    check(data);tmp=dst.with_suffix(dst.suffix+'.tmp');tmp.write_bytes(data);tmp.replace(dst);return
   except Exception:
    if attempt==2:raise
    time.sleep(2**attempt)
 with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(fetch,pins))
 print('Verified exact Poly Haven fort courtyard pins:',len(pins),sum(r['bytes'] for r in pins),'bytes')
if __name__=='__main__':prepare()
