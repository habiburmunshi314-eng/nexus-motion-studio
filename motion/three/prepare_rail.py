"""Provision exact CC0 civilian rail source models; no imported audio/video."""
from pathlib import Path
import hashlib,urllib.request,os,time
ROOT=Path(__file__).resolve().parent/'assets'/'rail'
FILES={
'steam-locomotive.glb':(2366492,'e28354896275f750d8bb7f40f4fbbd11ea5830e15867fa8e7e8db2c717cfd476','https://tevy.dev/models/steam-locomotive/v1/lod0.glb'),
'steam-tender.glb':(2807604,'1788d781807643fd1ad50f7bca4352335ba5a662356d5d443dc4f5cdc1f5b8a8','https://tevy.dev/models/steam-tender/v1/lod0.glb'),
'rail-track-straight.glb':(998460,'21f1a3025dc722c7463e67c0113cc7fbe1c2254606065e50de91d33d34e412ae','https://tevy.dev/models/rail-track-straight/v1/lod0.glb')}
def verify(path,size,digest):
 return path.is_file() and path.stat().st_size==size and hashlib.sha256(path.read_bytes()).hexdigest()==digest
def ensure(root=ROOT):
 root.mkdir(parents=True,exist_ok=True)
 for name,(size,digest,url) in FILES.items():
  dest=root/name
  if verify(dest,size,digest):continue
  if dest.exists():raise ValueError('Changed existing rail model '+name)
  tmp=dest.with_suffix('.part')
  for retry in range(3):
   try:
    req=urllib.request.Request(url,headers={'User-Agent':'NEXUS-asset-provisioner/1'})
    with urllib.request.urlopen(req,timeout=90) as resp,tmp.open('wb') as out:
     count=0
     while chunk:=resp.read(65536):
      count+=len(chunk)
      if count>size:raise ValueError('Oversized rail model')
      out.write(chunk)
    if not verify(tmp,size,digest):raise ValueError('Unverified rail model '+name)
    os.replace(tmp,dest);break
   except Exception:
    tmp.unlink(missing_ok=True)
    if retry==2:raise
    time.sleep(2**retry)
 print('Verified exact CC0 Tevy rail models:',len(FILES))
if __name__=='__main__':ensure()
