from pathlib import Path
import hashlib,urllib.request,json,struct,sys
ROOT=Path(__file__).resolve().parent
PAGE='https://tevy.dev/models/comms-satellite'
URL=PAGE+'/v1/lod0.glb';SHA='be6f1968079d7a5ab3f1be4cee9e507c63663d6b994fd31c23d44e6d71dffc04';BYTES=1850808
def verify(b):
 if len(b)!=BYTES or hashlib.sha256(b).hexdigest()!=SHA or b[:4]!=b'glTF':raise ValueError('Changed satellite visual GLB')
 n,t=struct.unpack_from('<II',b,12);assert t==0x4e4f534a
 d=json.loads(b[20:20+n]);assert d['asset']['copyright']=='CC0 1.0, https://tevy.dev'
 assert sum(d['accessors'][p['indices']]['count']//3 for m in d['meshes'] for p in m['primitives'])==6472
 assert {'dish','solar_wing_L','solar_wing_R','wing_L_panel_2','wing_R_panel_2','wing_L_panel_3','wing_R_panel_3','steerable_antenna'}<={n.get('name') for n in d['nodes']}
 return {'page':PAGE,'url':URL,'license':'CC0-1.0','bytes':BYTES,'sha256':SHA,'triangles':6472}
def provision(p):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():return verify(p.read_bytes())
 with urllib.request.urlopen(URL,timeout=90) as r:b=r.read(BYTES+1)
 result=verify(b);part=p.with_suffix('.part');part.write_bytes(b);part.replace(p);return result
if __name__=='__main__':print(json.dumps(provision(sys.argv[1] if len(sys.argv)>1 else ROOT/'assets'/'orbital_visual'/'satellite.glb'),indent=2))
