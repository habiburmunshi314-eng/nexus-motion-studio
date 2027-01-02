"""Route-specific audited freshwater assets, no unpinned external model."""
from pathlib import Path
import hashlib,json,urllib.request,sys,struct
ROOT=Path(__file__).resolve().parent
PINS=ROOT/'medaka_pins.json';DEST=ROOT/'assets'/'medaka'
EXPECTED={'medaka.glb':('55ecb0c75756019ba815c5770f7ca029c46d200225dedb0dc03b746d326438f8',1531084),
 'pebble_diff.jpg':('8a52d8712e8fc184eee1f8fd4598f051c9d82dfa00371b1b88e1d2c7518faa56',868952),
 'pebble_normal.jpg':('80ea9d0cf01402632e1161def4d4f4efc99df21c5382de90c8c16ee827ea7735',1212799),
 'pebble_rough.jpg':('d701e0e4efc4159d6c4dd5192e291ed47901a17eaca23d9f105e17fb7787464d',495688)}
def verify_bytes(row,b):
 if row['file'] not in EXPECTED or EXPECTED[row['file']]!=(row['sha256'],row['size']) or row['license']!='CC0' or len(b)!=row['size'] or hashlib.sha256(b).hexdigest()!=row['sha256']:raise ValueError('Medaka exact asset mismatch '+row['file'])
 if row['file']=='medaka.glb':
  if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=row['gitBlob']:raise ValueError('Medaka source blob mismatch')
  if b[:4]!=b'glTF' or struct.unpack_from('<I',b,4)[0]!=2 or struct.unpack_from('<I',b,8)[0]!=len(b):raise ValueError('Medaka GLB header mismatch')
  n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n]);a=d.get('asset',{});skin=d.get('skins',[]);mesh=d.get('meshes',[]);anim=d.get('animations',[])
  if a.get('copyright')!='ffish.asia | floraZia.com' or len(skin)!=1 or len(skin[0]['joints'])!=39 or len(mesh)!=1 or len(anim)!=1 or len(anim[0]['channels'])!=117 or d['accessors'][mesh[0]['primitives'][0]['attributes']['POSITION']]['count']!=11998:raise ValueError('Medaka exact rig contract mismatch')
 elif hashlib.md5(b).hexdigest()!=row['md5'] or b[:2]!=b'\xff\xd8':raise ValueError('Pebble texture source bytes mismatch')
 return True
def prepare(verify_only=False):
 p=json.loads(PINS.read_text());rows=[p['model'],*p['pebbles']];DEST.mkdir(parents=True,exist_ok=True)
 if set(r['file'] for r in rows)!=set(EXPECTED):raise ValueError('Incomplete or duplicate medaka pin set')
 for r in rows:
  f=DEST/r['file']
  if not f.exists():
   if verify_only:raise ValueError('Missing prepared medaka file '+r['file'])
   url=r['url']
   if r['file']=='medaka.glb':
    if url!='https://raw.githubusercontent.com/code4fukui/vr-medaka/bce2b44026055192c6f3c5c5b272d8b68c444e0e/Q12296-1-2_animation_2.glb':raise ValueError('Unapproved medaka URL')
   elif not url.startswith('https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/ganges_river_pebbles/'):raise ValueError('Unapproved pebble URL')
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NEXUS-Quality-Lab/1.0'}),timeout=90) as q:b=q.read(r['size']+1)
   verify_bytes(r,b);f.write_bytes(b)
  verify_bytes(r,f.read_bytes())
 s=ROOT/'assets'/p['stoneTexture']['file']
 if not s.is_file() or hashlib.sha256(s.read_bytes()).hexdigest()!='429315865fd89c150272592f6d93def174c6f69804a565ff08e53627a885579b':raise ValueError('Missing audited stone texture; run prepare_quality.py first')
 print('Verified exact CC0 medaka (39 bones, 117 animation tracks) and three river-pebble maps.')
if __name__=='__main__':prepare('--verify-only' in sys.argv)
