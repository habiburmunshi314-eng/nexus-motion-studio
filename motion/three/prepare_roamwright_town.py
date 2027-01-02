"""Provision only the observed civilian town module closure and notices.
No example maps, media, combat, branding, or source demos."""
from pathlib import Path,PurePosixPath
import hashlib,json,urllib.request,tarfile,tempfile
ROOT=Path(__file__).resolve().parent
COMMIT='06a78a1dc144cd92204f5bc1b5b59cbe6f55ec92'
ARCHIVE_SHA='c7d79ae015d8237271e6ef4fac5c3b5239fd8dfd45af5a26308dd84529ccee33'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def provision():
 data=json.loads((ROOT/'roamwright_town_pins.json').read_text())
 if (data['commit'],data['archive_sha256'],data['license'],data['repository'])!=(COMMIT,ARCHIVE_SHA,'MIT','enestaylan/roamwright') or len(data['files'])!=200:raise ValueError('Unexpected source pins')
 dest=ROOT/'vendor/roamwright';dest.mkdir(parents=True,exist_ok=True)
 names=set()
 for r in data['files']:
  n=PurePosixPath(r['path'])
  if n.is_absolute() or '..' in n.parts or str(n)!=r['path'] or str(n) in names or (n.parts[0] not in ('geometry','math','motion','rendering','runtime','licenses','LICENSE')) or (n.parts[0] not in ('LICENSE','licenses') and n.suffix!='.js') or any(x in str(n) for x in ('weapon','combat','arrow-parts')):raise ValueError('Unapproved module path')
  names.add(str(n))
  if (dest/n).exists() and ((dest/n).stat().st_size!=r['bytes'] or sha(dest/n)!=r['sha256']):raise ValueError('Changed cached source '+str(n))
 if all((dest/r['path']).exists() for r in data['files']):
  print('Verified 196 civilian source modules and 4 notices from exact pinned MIT release.');return
 with tempfile.TemporaryDirectory() as td:
  archive=Path(td)/'source.tar.gz'
  with urllib.request.urlopen('https://codeload.github.com/enestaylan/roamwright/tar.gz/'+COMMIT,timeout=90) as f,archive.open('wb') as o:
   while chunk:=f.read(1024*1024):o.write(chunk)
  if sha(archive)!=ARCHIVE_SHA:raise ValueError('Source archive changed')
  with tarfile.open(archive,'r:gz') as t:
   for r in data['files']:
    p=dest/r['path'];m=t.getmember('roamwright-'+COMMIT+'/'+r['path'])
    if not m.isfile() or m.size!=r['bytes']:raise ValueError('Unexpected source file')
    raw=t.extractfile(m).read()
    if hashlib.sha256(raw).hexdigest()!=r['sha256']:raise ValueError('Unverified source bytes')
    p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 print('Verified 196 civilian source modules and 4 notices from exact pinned MIT release.')
if __name__=='__main__':provision()
