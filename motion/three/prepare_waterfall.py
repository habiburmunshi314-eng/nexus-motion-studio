"""Provision three exact CC0 Poly Haven Rock 3 textures; no source media.
Only official pinned URLs, verified byte size and SHA-256; reuse valid files.
"""
from pathlib import Path
import hashlib,urllib.request,os,time
ROOT=Path(__file__).resolve().parent/'assets'/'waterfall'
FILES={
'rock_3_Diffuse.jpg':(3274198,'2e7d3905a272ac7a83b0011e8d453909a6a69bb020bfa99ea1e203c9f7d549df','https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rock_3/rock_3_diff_2k.jpg'),
'rock_3_nor_gl.jpg':(4268677,'018b06ff3c50f5bfca8619bd6807d20a35186fea8e02b18e85d0564932beade6','https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rock_3/rock_3_nor_gl_2k.jpg'),
'rock_3_Rough.jpg':(1334746,'6e99d48bd19758e3bc7d008165fa14804da6c7a2a5f654f42a5b277198873c3a','https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rock_3/rock_3_rough_2k.jpg')}
def verify(path,size,digest):
 return path.is_file() and path.stat().st_size==size and hashlib.sha256(path.read_bytes()).hexdigest()==digest
def ensure(root=ROOT):
 root.mkdir(parents=True,exist_ok=True)
 for name,(size,digest,url) in FILES.items():
  dest=root/name
  if verify(dest,size,digest):continue
  if dest.exists():raise ValueError('Changed existing waterfall texture '+name)
  tmp=dest.with_suffix('.part')
  for retry in range(3):
   try:
    request=urllib.request.Request(url,headers={'User-Agent':'NEXUS-asset-provisioner/1'})
    with urllib.request.urlopen(request,timeout=90) as response, tmp.open('wb') as out:
     total=0
     while chunk:=response.read(65536):
      total+=len(chunk)
      if total>size:raise ValueError('Oversized waterfall texture')
      out.write(chunk)
    if not verify(tmp,size,digest):raise ValueError('Unverified waterfall texture '+name)
    os.replace(tmp,dest);break
   except Exception:
    tmp.unlink(missing_ok=True)
    if retry==2:raise
    time.sleep(2**retry)
 print('Verified exact Poly Haven Rock 3 maps:',len(FILES))
if __name__=='__main__':ensure()
