"""Provision one exact CC0 civilian articulated hauler. No raw source binaries committed."""
import hashlib,json,os,urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent
def prepare():
 p=json.loads((HERE/'articulated_truck_pins.json').read_text())['dump-truck'];d=HERE/'assets'/'articulated_truck';d.mkdir(parents=True,exist_ok=True);f=d/p['file']
 def valid(q):return q.exists()and q.stat().st_size==p['bytes']and hashlib.sha256(q.read_bytes()).hexdigest()==p['sha256']
 if p['license']!='CC0-1.0':raise ValueError('Wrong truck license')
 if valid(f):return
 part=f.with_suffix('.part')
 try:
  with urllib.request.urlopen(p['url'],timeout=120)as r,part.open('wb')as w:
   n=0
   while chunk:=r.read(1024*1024):
    n+=len(chunk)
    if n>p['bytes']:raise ValueError('Truck asset size changed')
    w.write(chunk)
  if not valid(part):raise ValueError('Truck exact pin changed')
  os.replace(part,f)
 finally:part.unlink(missing_ok=True)
if __name__=='__main__':prepare()
