"""Verify one explicitly CC0 civilian fishing vessel. No credentials or bulk assets."""
from pathlib import Path
import hashlib,urllib.request,json,struct
ROOT=Path(__file__).resolve().parent
URL='https://mint.gg/free-3d-models/download/small-fishing-boat.glb'
PAGE='https://mint.gg/free-3d-models/small-fishing-boat'
SHA='9c0f582916f85eeca4995e682bb6ef66a58bea8e98af27e401c5881a99ba1c30'
BYTES=2975268
def verify(data):
    if len(data)!=BYTES or hashlib.sha256(data).hexdigest()!=SHA or data[:4]!=b'glTF':raise ValueError('Changed audited fishing vessel bytes')
    n,t=struct.unpack_from('<II',data,12)
    if t!=0x4e4f534a:raise ValueError('Invalid GLB JSON')
    d=json.loads(data[20:20+n])
    if len(d['meshes'])!=1 or len(d['images'])!=3 or any('uri' in row for row in d['images']+d['buffers']) or d.get('animations') or d.get('extensionsRequired'):raise ValueError('Unexpected vessel payload')
    tris=sum(d['accessors'][p['indices']]['count']//3 for m in d['meshes'] for p in m['primitives'])
    if tris!=19878:raise ValueError('Vessel triangle count mismatch')
    return {'source':PAGE,'url':URL,'license':'CC0-1.0','sha256':SHA,'bytes':BYTES,'triangles':tris}
def provision():
    p=ROOT/'assets'/'ocean'/'fishing-boat.glb';p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():data=p.read_bytes()
    else:
        req=urllib.request.Request(URL,headers={'User-Agent':'NEXUS-Lab/1.0'})
        with urllib.request.urlopen(req,timeout=90) as res:data=res.read(BYTES+1)
    fact=verify(data)
    if not p.exists():p.write_bytes(data)
    return fact
if __name__=='__main__':print(json.dumps(provision(),indent=2))
