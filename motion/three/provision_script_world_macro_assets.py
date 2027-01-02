"""Dormant lab only: explicitly verify/provision exact pinned CC0 textures."""
import argparse,hashlib,io,json,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def get(url,limit):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NEXUS-Quality-Lab/1.0'}),timeout=60) as r:return r.read(limit+1)
def require(ok,msg):
 if not ok:raise ValueError(msg)
def provision(directory,*,lab_only=False,allow_download=False):
 require(lab_only is True,'Explicit dormant lab only')
 require(not directory.is_symlink(),'No symlink asset directory')
 rows=json.loads((ROOT/'script_world_macro_asset_receipt.json').read_text());require(len(rows)==9,'Exact nine texture receipt required')
 archive=None
 for row in rows:
  require(row['license']=='CC0' and Path(row['file']).name==row['file'],'Invalid texture receipt')
  p=directory/row['file'];require(not p.is_symlink(),'No symlink texture')
  if p.exists():data=p.read_bytes()
  else:
   require(allow_download,'Missing pinned texture; verify-only mode does not download: '+row['file'])
   if row['asset']=='ambientcg_grass002':
    require(row['archiveUrl']=='https://ambientcg.com/get?file=Grass002_1K-JPG.zip','Wrong Grass002 source')
    if archive is None:
     whole=get(row['archiveUrl'],row['archiveBytes']);require(len(whole)==row['archiveBytes'] and sha(whole)==row['archiveSha256'],'Grass002 archive mismatch');archive=zipfile.ZipFile(io.BytesIO(whole))
    data=archive.read(row['archiveMember']);require(format(archive.getinfo(row['archiveMember']).CRC,'08x')==row['archiveMemberCRC32'],'Grass002 member mismatch')
   else:
    require(row['asset'] in ('forest_floor','rocky_terrain') and row['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/'),'Wrong Poly Haven source');data=get(row['url'],row['bytes'])
  require(len(data)==row['bytes'] and sha(data)==row['sha256'],'Texture byte mismatch '+row['file'])
  if not p.exists():
   directory.mkdir(parents=True,exist_ok=True)
   with p.open('xb') as f:f.write(data)
 return sum(r['bytes'] for r in rows)
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--assets',type=Path,required=True);a.add_argument('--lab-only',action='store_true');a.add_argument('--allow-download',action='store_true');p=a.parse_args();print('Verified exact nine CC0 texture pins',provision(p.assets,lab_only=p.lab_only,allow_download=p.allow_download),'bytes')
