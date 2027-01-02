from pathlib import Path
import hashlib,urllib.request,json,struct,sys
ROOT=Path(__file__).resolve().parent
PAGE='https://tevy.dev/models/car-ferry'
URL=PAGE+'/v1/lod0.glb';SHA='c6afaae8bb66da747e3059d5dc17df56a221a94e6a13c8e9a199ddeb9154e0d5';BYTES=2975148
def verify(b):
 if len(b)!=BYTES or hashlib.sha256(b).hexdigest()!=SHA or b[:4]!=b'glTF':raise ValueError('Changed ferry GLB')
 n,t=struct.unpack_from('<II',b,12);assert t==0x4e4f534a
 d=json.loads(b[20:20+n]);assert d['asset']['copyright']=='CC0 1.0, https://tevy.dev'
 assert sum(d['accessors'][p['indices']]['count']//3 for m in d['meshes'] for p in m['primitives'])==52069
 assert {'propeller_L','propeller_R','radar_scanner','rudder_L','rudder_R','bow_visor','bow_ramp','stern_ramp'}<={n.get('name') for n in d['nodes']}
 return {'page':PAGE,'url':URL,'license':'CC0-1.0','bytes':BYTES,'sha256':SHA,'triangles':52069}
def provision(p):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():return verify(p.read_bytes())
 with urllib.request.urlopen(URL,timeout=90) as r:b=r.read(BYTES+1)
 result=verify(b);part=p.with_suffix('.part');part.write_bytes(b);part.replace(p);return result
if __name__=='__main__':print(json.dumps(provision(sys.argv[1] if len(sys.argv)>1 else ROOT/'assets'/'ferry'/'car-ferry.glb'),indent=2))
