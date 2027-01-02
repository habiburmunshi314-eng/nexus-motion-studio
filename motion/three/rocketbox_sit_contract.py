"""Exact authored male sit-down to one-second idle. 118 fixed encoded frames;
dry daylight woodland and one calibrated deformable pad only."""
from pathlib import Path
import json,hashlib,math,re
try:from .rocketbox_seat_contract import APPROVED,pose_digest,integer,number,bound,vec,near
except ImportError:from rocketbox_seat_contract import APPROVED,pose_digest,integer,number,bound,vec,near
PINS=json.loads(Path(__file__).with_name('rocketbox_pins.json').read_text())
SIT_VERSION='rocketbox-sit-idle-v1';ASSET='Male_Adult_01';FRAMES=118
def eligible_sit(q):
 a=q.get('actor_profile');g=q.get('rocketbox_group');start=q.get('start');count=q.get('frames')
 return bool(q.get('rocketbox_version')==SIT_VERSION and q.get('rocketbox_asset')==ASSET and 'sit_idle' in PINS['approvedPairs'][ASSET] and q.get('rocketbox_clip')=='sit_idle' and q.get('scene')=='forest' and q.get('location')=='forest' and q.get('light')=='day' and q.get('wet') is False and q.get('parked') is True and q.get('action')=='default' and integer(q.get('crowd_count')) and q['crowd_count']==0
  and not any(q.get(k) for k in ('stationary_version','stationary_track','gait','gait_track','textured_lead','tevy_forest','rocketbox_prop','rocketbox_source_start')) and isinstance(a,dict) and isinstance(a.get('id'),str) and re.fullmatch('[a-f0-9]{16}',a['id']) and integer(a.get('age')) and 18<=a['age']<=65 and a.get('wardrobe')=='modern_neutral' and a.get('female') is False and integer(q.get('layout')) and 0<=q['layout']<=0xffffffff and q.get('rocketbox_frames')==FRAMES and integer(g) and g>=0 and integer(start) and start>=g and integer(count) and 1<=count<=FRAMES and start+count<=g+FRAMES and q.get('camera') in ('push','arc','pull'))
def sit_world_key(q):
 if not eligible_sit(q):raise ValueError('Unverified male sit transition')
 return (SIT_VERSION,q['layout'],q['rocketbox_group'],FRAMES,ASSET,'sit_idle',json.dumps(q['actor_profile'],sort_keys=True,separators=(',',':')))
def angles(a,b):
 if len(a)<560 or len(b)<560:raise ValueError('Missing actual source joint pose')
 out=[]
 for i in range(80):
  x=a[7*i+3:7*i+7];y=b[7*i+3:7*i+7]
  if not vec(x,4) or not vec(y,4) or math.hypot(*x)<9000 or math.hypot(*y)<9000:raise ValueError('Malformed quantized joint')
  out.append(2*math.acos(min(1,abs(sum(p*q for p,q in zip(x,y))/(math.hypot(*x)*math.hypot(*y))))))
 return max(out)
def verify_source_seam(seam):
 if not isinstance(seam,dict) or not bound(seam.get('hipDelta'),0,.00001) or not bound(seam.get('maxAngle'),0,.01):raise ValueError('Source sit-idle seam changed')
 for p in [seam.get('end'),seam.get('idle')]:
  if not isinstance(p,list) or len(p)!=560 or not all(number(v) and v==int(v) and abs(v)<1e8 for v in p):raise ValueError('Source seam pose absent')
 if not near(seam['maxAngle'],angles(seam['end'],seam['idle']),1e-7):raise ValueError('Source seam pose mismatch')
def verify_meta(q,m):
 if not eligible_sit(q) or not isinstance(m,dict):raise ValueError('Invalid sit transition')
 r=PINS['models'][ASSET];a=PINS['animations']['male'];s=APPROVED[ASSET]
 if m.get('actor')!=q['actor_profile']['id'] or m.get('asset')!=ASSET or m.get('modelSha256')!=r['sha256'] or m.get('animSha256')!=a['sha256'] or not isinstance(m.get('world'),str) or m.get('clip')!='sit_down_chair+sit_chair_idle' or m.get('maxFrames')!=FRAMES or m.get('transitionFrame')!=87 or m.get('triangles')!=r['triangles'] or m.get('bones')!=80 or not integer(m.get('skinned')) or m['skinned']<2 or not bound(m.get('hipScale'),.9,1.1) or m.get('vertexCounts')!=s['samples']:raise ValueError('Exact male sit source rig mismatch')
 clips=m.get('spec',{})
 if set(clips)!=set(s['source']) or any(not near(clips[c].get('duration'),v[0]) or clips[c].get('tracks')!=v[1] or not bound(clips[c].get('maxRestAngle'),0,.025) for c,v in s['source'].items()):raise ValueError('Exact source animation changed')
 chair=m.get('chair',{})
 if not near(chair.get('top'),s['chairTop'],.00002) or not near(chair.get('hipZ'),s['hipZ'],.00002) or not near(chair.get('cx'),0) or not near(chair.get('cz'),chair['hipZ']-.025) or not near(chair.get('backZ'),chair['cz']-.29) or chair.get('w')!=.5 or chair.get('d')!=.4 or chair.get('basis')!='actual final pose underside':raise ValueError('Calibrated chair changed')
 if m.get('environment')!='woodland-clearing-v1' or m.get('license')!='CC0' or m.get('terrainMeshes')!=3 or m.get('trees')!=48 or m.get('treeTriangles')!=317298 or m.get('grassClusters')!=8500:raise ValueError('Missing approved woodland')
 verify_source_seam(m.get('seam'))
 return m
def verify_row(q,i,offset,res,m):
 verify_meta(q,m);n=i+offset;row=res.get('sit',{});cam=res.get('cameraProof',{})
 if not integer(i) or not 0<=i<q['frames'] or offset!=q['start']-q['rocketbox_group'] or row.get('frame')!=n or not 0<=n<FRAMES or row.get('name')!=('sit_down_chair' if n<=87 else 'sit_chair_idle') or not near(row.get('t'),n/30 if n<=87 else (n-87)/30) or res.get('actor')!=m['actor'] or res.get('modelSha256')!=m['modelSha256'] or res.get('animSha256')!=m['animSha256']:raise ValueError('Exact sit clock or cast mismatch')
 hip=row.get('hip')
 if not vec(hip,3) or not bound(hip[0],-.10,.10) or not bound(hip[1],.52,.94) or not bound(hip[2],-.51,.06) or not bound(row.get('dy'),-.026,.026) or res.get('pos')!=dict(zip('xyz',hip)):raise ValueError('Authored sit root placement invalid')
 if n==0 and hip[1]<.83 or n>=87 and not bound(hip[1],.57,.65):raise ValueError('Expected standing start and seated end')
 foot=row.get('foot',{})
 if set(foot)!=set(('left','right')):raise ValueError('Missing actual sole ray')
 gaps=[]
 for f in foot.values():
  p=f.get('point');g=f.get('gap');gy=f.get('groundY')
  if not vec(p,3) or not near(gy,0) or not bound(g,-.001,.035) or not near(p[1]-gy,g):raise ValueError('Actual sole ground mismatch')
  gaps.append(g)
 if abs(min(gaps))>.001:raise ValueError('No supporting sole')
 s=row.get('seat',{});p=s.get('point');c=m['chair']
 if not bound(s.get('compression'),0,.020) or not near(s.get('padBottom'),c['top']-.055) or not near(s.get('padTop'),c['top']-s['compression']) or not bound(s.get('penetration'),0,.006) or s.get('backHits')!=0 or s.get('hardHits')!=[0]*7 or not integer(s.get('samples')) or not integer(s.get('contact')) or not 0<=s['contact']<=s['samples']<=m['vertexCounts']['seat']:raise ValueError('Deformed actual chair support invalid')
 if p is None:
  if n>=38 or s['samples']!=0 or s['contact']!=0 or s.get('gap') is not None or s.get('seatY') is not None or s['compression']!=0:raise ValueError('Missing required seat contact')
 else:
  if not vec(p,3) or abs(p[0]-c['cx'])>.251 or abs(p[2]-c['cz'])>.201 or not near(s.get('seatY'),s['padTop']) or not bound(s.get('gap'),-.006,1) or not near(p[1]-s['seatY'],s['gap']) or n>=38 and (abs(s['gap'])>.006 or s['contact']<3):raise ValueError('Actual dynamic pad ray/contact invalid')
  if not near(s['compression'],max(0,min(.020,c['top']-p[1]-.002)),1e-7):raise ValueError('Changed bounded pad deformation')
 if row.get('pose')!=res.get('pose'):raise ValueError('Changed actual sitting source pose')
 digest=pose_digest(row['pose'])
 if not vec(cam.get('position'),3) or cam.get('target')!=[0,.92,hip[2]+.17] or cam.get('visibleBones')!=80 or not bound(cam.get('maxBoneX'),0,.83) or not bound(cam.get('maxBoneY'),0,.9) or not integer(res.get('triangles')) or res['triangles']<100000:raise ValueError('Actual seated transition framing invalid')
 return {**row,'poseValues':row['pose'],'pose':digest,'camera':cam,'triangles':res['triangles']}
def verify_compact(q,i,offset,r,m):
 row={k:v for k,v in r.items() if k not in ('pose','poseValues','camera','triangles')};row['pose']=r.get('poseValues');hip=row.get('hip')
 if not vec(hip,3):raise ValueError('Malformed sit hip')
 res={'actor':m['actor'],'modelSha256':m['modelSha256'],'animSha256':m['animSha256'],'sit':row,'pose':row['pose'],'pos':dict(zip('xyz',hip)),'cameraProof':r.get('camera'),'triangles':r.get('triangles')}
 if verify_row(q,i,offset,res,m)!=r:raise ValueError('Persisted sit frame differs')
 return r
def verify_step(a,b):
 if b['frame']!=a['frame']+1 or math.dist(a['hip'],b['hip'])>.030 or abs(a['seat']['compression']-b['seat']['compression'])>.007:raise ValueError('Sit fixed tick/root/cushion discontinuity')
 ang=angles(a.get('poseValues',a['pose']),b.get('poseValues',b['pose']))
 if ang>.25 or b['frame']==88 and (ang>.025 or math.dist(a['hip'],b['hip'])>.009):raise ValueError('Actual sit-to-idle played pose seam failed')
