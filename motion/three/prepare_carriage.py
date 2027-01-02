"""Provision exact licensed source horse/cart and CC0 wood textures; no raw GLBs committed."""
import json,hashlib,urllib.request,os
from pathlib import Path
HERE=Path(__file__).resolve().parent;DEST=HERE/'assets'/'carriage'
def prepare():
 DEST.mkdir(parents=True,exist_ok=True)
 pins=list(json.loads((HERE/'carriage_pins.json').read_text()).values())+json.loads((HERE/'carriage_wood_pins.json').read_text())
 for p in pins:
  if p['license']!='CC0-1.0':raise ValueError('Wrong carriage source license')
  target=DEST/p['file']
  def valid(path):return path.exists()and path.stat().st_size==p['bytes']and hashlib.sha256(path.read_bytes()).hexdigest()==p['sha256']
  if valid(target):continue
  part=target.with_suffix(target.suffix+'.part')
  try:
   req=urllib.request.Request(p['url'],headers={'User-Agent':'NEXUS Motion Studio CC0 asset preparation'})
   with urllib.request.urlopen(req,timeout=120) as r,part.open('wb')as f:
    n=0
    while chunk:=r.read(1024*1024):
     n+=len(chunk)
     if n>p['bytes']:raise ValueError('Unexpected asset size '+p['file'])
     f.write(chunk)
   if not valid(part):raise ValueError('Exact pinned carriage asset mismatch '+p['file'])
   os.replace(part,target)
  finally:part.unlink(missing_ok=True)
  print(p['file'],p['sha256'])
if __name__=='__main__':prepare()
