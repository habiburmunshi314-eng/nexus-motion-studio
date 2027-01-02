"""Pinned source-only CC0 library furnishing provisioning, no media commit."""
import hashlib,json,re,time,urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent
PIN_SHA='6ae2f024d4a8426f75407fbaefdb7afe4f7521f6c1d239f3a704c805cb000233'
def prepare():
 raw=(ROOT/'historic_library_pins.json').read_bytes()
 if hashlib.sha256(raw).hexdigest()!=PIN_SHA:raise ValueError('Changed source library manifest')
 pins=json.loads(raw)
 if len(pins)!=23:raise ValueError('Wrong exact source pin count')
 def fetch(r):
  if r['license']!='CC0-1.0' or r['slug'] not in ('wooden_bookshelf_worn','book_encyclopedia_set_01','small_wooden_table_01','large_castle_door') or '..' in r['file'] or Path(r['file']).is_absolute() or not r['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Models/'):raise ValueError('Unverified library asset')
  dst=ROOT/'assets'/'historic_library'/r['slug']/r['file'];dst.parent.mkdir(parents=True,exist_ok=True)
  def check(data):
   if len(data)!=r['bytes'] or hashlib.sha256(data).hexdigest()!=r['sha256'] or hashlib.md5(data).hexdigest()!=r['md5']:raise ValueError('Changed exact source file '+r['file'])
  if dst.exists():check(dst.read_bytes());return
  for attempt in range(3):
   try:
    with urllib.request.urlopen(urllib.request.Request(r['url'],headers={'User-Agent':'NEXUS-asset-provisioner/1'}),timeout=45) as resp:
     if not resp.geturl().startswith('https://dl.polyhaven.org/'):raise ValueError('Unverified redirect')
     data=resp.read(r['bytes']+1)
    check(data);tmp=dst.with_suffix(dst.suffix+'.tmp');tmp.write_bytes(data);tmp.replace(dst);return
   except Exception:
    if attempt==2:raise
    time.sleep(2**attempt)
 with ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(fetch,pins))
 from prepare_fort import prepare as prepare_stone
 prepare_stone()
 print('Verified CC0 library exact',len(pins),sum(r['bytes'] for r in pins),'bytes')
if __name__=='__main__':prepare()
