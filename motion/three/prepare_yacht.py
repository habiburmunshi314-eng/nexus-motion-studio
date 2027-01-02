from pathlib import Path
import hashlib,urllib.request,json,struct,sys
ROOT=Path(__file__).resolve().parent
PAGE='https://tevy.dev/models/sailing-yacht'
URL=PAGE+'/v1/lod0.glb';SHA='67f96c2fafba81596b38d88f5d93fe7667ea6c0a2170f058b2b42df05f83705f';BYTES=2848940
def verify(b):
 if len(b)!=BYTES or hashlib.sha256(b).hexdigest()!=SHA or b[:4]!=b'glTF':raise ValueError('Changed yacht GLB')
 n,t=struct.unpack_from('<II',b,12);assert t==0x4e4f534a
 d=json.loads(b[20:20+n]);assert d['asset']['copyright']=='CC0 1.0, https://tevy.dev'
 assert sum(d['accessors'][p['indices']]['count']//3 for n in d['nodes'] if 'mesh' in n for p in d['meshes'][n['mesh']]['primitives'])==26771
 assert {'boom','mainsail_set','mainsail_furled','genoa_set','genoa_furled','propeller','rudder','swim_platform','wheel_L','wheel_R'}<={n.get('name') for n in d['nodes']}
 return {'page':PAGE,'url':URL,'license':'CC0-1.0','bytes':BYTES,'sha256':SHA,'triangles':26771}
def provision(p):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():return verify(p.read_bytes())
 with urllib.request.urlopen(URL,timeout=90) as r:b=r.read(BYTES+1)
 result=verify(b);part=p.with_suffix('.part');part.write_bytes(b);part.replace(p);return result
if __name__=='__main__':print(json.dumps(provision(sys.argv[1] if len(sys.argv)>1 else ROOT/'assets'/'yacht'/'sailing-yacht.glb'),indent=2))
