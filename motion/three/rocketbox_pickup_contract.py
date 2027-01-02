"""Exact generic adult M01 slim carton pickup, no release or arbitrary props."""
from pathlib import Path
import json,math,re
try:from .rocketbox_seat_contract import pose_digest,integer,number,bound,vec,near
except ImportError:from rocketbox_seat_contract import pose_digest,integer,number,bound,vec,near
PINS=json.loads(Path(__file__).with_name('rocketbox_pins.json').read_text())
DONOR=json.loads(Path(__file__).with_name('rocketbox_pickup_pins.json').read_text())
PICKUP_VERSION='rocketbox-pickup-v1';ASSET='Male_Adult_01';FRAMES=37
TABLE={'center':[.2650198128914565,.7644494228787088],'yaw':0,'width':.44,'depth':.42,'top':.7267106722781135,'slabThickness':.025,'legWidth':.032,'legInset':.033}
DIM=[.011170335052158139,.1,.042]
def eligible_pickup(q):
 a=q.get('actor_profile');g=q.get('rocketbox_group');start=q.get('start');count=q.get('frames')
 return bool(q.get('rocketbox_version')==PICKUP_VERSION and q.get('rocketbox_asset')==ASSET and 'pickup_carton' in PINS['approvedPairs'][ASSET] and q.get('rocketbox_clip')=='pickup_carton' and q.get('scene')=='forest' and q.get('location')=='forest' and q.get('light')=='day' and q.get('wet') is False and q.get('parked') is True and q.get('action')=='default' and integer(q.get('crowd_count')) and q['crowd_count']==0 and not any(q.get(k) for k in ('stationary_version','stationary_track','gait','gait_track','textured_lead','tevy_forest','rocketbox_prop','rocketbox_source_start')) and isinstance(a,dict) and isinstance(a.get('id'),str) and re.fullmatch('[a-f0-9]{16}',a['id']) and integer(a.get('age')) and 18<=a['age']<=65 and a.get('wardrobe')=='modern_neutral' and a.get('female') is False and integer(q.get('layout')) and 0<=q['layout']<=0xffffffff and q.get('rocketbox_frames')==FRAMES and integer(g) and g>=0 and integer(start) and start>=g and integer(count) and 1<=count<=FRAMES and start+count<=g+FRAMES and q.get('camera') in ('push','arc','pull'))
def pickup_world_key(q):
 if not eligible_pickup(q):raise ValueError('Unsupported exact carton pickup')
 return (PICKUP_VERSION,q['layout'],q['rocketbox_group'],FRAMES,ASSET,'pickup_carton',json.dumps(q['actor_profile'],sort_keys=True,separators=(',',':')))
def unit(v):return vec(v,4) and near(math.hypot(*v),1,1e-5)
def qdist(a,b):return min(math.dist(a,b),math.dist(a,[-v for v in b]))
def mul(a,b):
 x,y,z,w=a;X,Y,Z,W=b
 return [w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z]
def rotate(q,v):return mul(mul(q,[*v,0]),[-q[0],-q[1],-q[2],q[3]])[:3]
def verify_meta(q,m):
 if not eligible_pickup(q) or not isinstance(m,dict):raise ValueError('Invalid pickup setup')
 if m.get('actor')!=q['actor_profile']['id'] or m.get('asset')!=ASSET or m.get('modelSha256')!=PINS['models'][ASSET]['sha256'] or m.get('donorSha256')!=DONOR['members'][0]['sha256'] or m.get('mannequinSha256')!=DONOR['members'][1]['sha256'] or m.get('clip')!='Action_pick_up_from_a_table' or not isinstance(m.get('world'),str) or m.get('bones')!=80 or m.get('triangles')!=7440 or m.get('skinned')!=3 or m.get('mapped')!=52 or m.get('tracks')!=67 or not near(m.get('donorDuration'),.8) or m.get('outputFrames')!=37 or m.get('sourceGraspFrame')!=8 or m.get('outputGraspFrame')!=16 or m.get('material')!='burgundy-carton/procedural-oak-v1':raise ValueError('Exact pickup actor/donor/scene changed')
 mapping=m.get('boneNames')
 if not isinstance(mapping,list) or len(mapping)!=52 or any(not isinstance(x,list) or len(x)!=2 or not all(isinstance(z,str) for z in x) for x in mapping) or len(set(x[0] for x in mapping))!=52 or len(set(x[1] for x in mapping))!=52 or ['hand_l','bip01 l hand'] not in mapping or m.get('samples')!={'leftsole':288,'rightsole':290,'lthumb':60,'lindex':44,'lmiddle':44,'lhand':154}:raise ValueError('Pickup anatomical map changed')
 if m.get('table')!=TABLE or m.get('boxDimensions')!=DIM or not vec(m.get('restPos'),3) or not unit(m.get('restQuat')) or not vec(m.get('localGrip'),3) or not unit(m.get('localGripQuat')) or not near(m['restPos'][1]-DIM[1]/2,TABLE['top']):raise ValueError('Exact grounded table/carton calibration changed')
 if m.get('environment')!='woodland-clearing-v1' or m.get('license')!='CC0' or m.get('terrainMeshes')!=3 or m.get('trees')!=48 or m.get('treeTriangles')!=317298 or m.get('grassClusters')!=8500:raise ValueError('Missing exact woodland geometry')
 return m
def verify_row(q,i,offset,res,m):
 verify_meta(q,m);n=i+offset;r=res.get('pickup',{});c=res.get('cameraProof',{})
 if not integer(i) or not 0<=i<q['frames'] or offset!=q['start']-q['rocketbox_group'] or r.get('outputFrame')!=n or not 0<=n<37 or not near(r.get('frame'),n/2) or res.get('actor')!=m['actor'] or res.get('modelSha256')!=m['modelSha256'] or res.get('donorSha256')!=m['donorSha256']:raise ValueError('Pickup actor/clock mismatch')
 hip=r.get('hip');w=r.get('leftWrist');wq=r.get('wristQuaternion');loc=r.get('gripLocal');lq=r.get('gripLocalQuat')
 if not vec(hip,3) or not vec(w,3) or not unit(wq) or not vec(loc,3) or not unit(lq) or res.get('pos')!=dict(zip('xyz',hip)) or not bound(r.get('correction'),-.018,.018):raise ValueError('Pickup actual transform invalid')
 feet=r.get('soleRays',{})
 if set(feet)!=set(('left','right')):raise ValueError('Missing actual sole rays')
 for f in feet.values():
  p=f.get('point');hit=f.get('ground')
  if not vec(p,3) or not vec(hit,3) or not near(hit[0],p[0]) or not near(hit[2],p[2]) or not near(hit[1],0) or not bound(f.get('gap'),-.003,.012) or not near(p[1]-hit[1],f['gap']):raise ValueError('Actual sole ray mismatch')
 if abs(min(f['gap'] for f in feet.values()))>.003:raise ValueError('Missing support contact')
 o=r.get('object',{});p=o.get('pos');quat=o.get('quat')
 if not vec(p,3) or not unit(quat) or o.get('triangleHits')!=[0]*6 or o.get('tableHits')!=[0]*5 or o.get('overlap')!=0 or not near(o.get('tableTop'),TABLE['top']) or not bound(o.get('bottom'),TABLE['top']-.001,TABLE['top']+.50):raise ValueError('Pickup actual table/object intersection or support mismatch')
 bottom=min(p[1]+rotate(quat,[sx*DIM[0]/2,sy*DIM[1]/2,sz*DIM[2]/2])[1] for sx in (-1,1)for sy in (-1,1)for sz in (-1,1))
 if not near(o['bottom'],bottom):raise ValueError('Actual object bounds changed')
 if n<=16 and (math.dist(p,m['restPos'])>1e-6 or qdist(quat,m['restQuat'])>1e-6 or not near(bottom,TABLE['top'])):raise ValueError('Carton moved before actual grasp')
 if n>=16:
  sides=o.get('contactSides',{})
  if set(sides)!=set(('thumb','index')) or any(not isinstance(z,list) or len(z)!=2 or not all(integer(v) and v>=0 for v in z) for z in sides.values()) or sides['thumb'][0]<1 or sides['index'][1]<1 or not bound(o.get('thumbNear'),0,.003) or not bound(o.get('indexNear'),0,.003) or math.dist(loc,m['localGrip'])>1e-6 or qdist(lq,m['localGripQuat'])>1e-6:raise ValueError('Actual opposing grip/contact changed')
  if math.dist(p,[x+y for x,y in zip(w,rotate(wq,loc))])>1e-6 or qdist(quat,mul(wq,lq))>1e-6:raise ValueError('Rigid attachment transform changed')
 if r.get('pose')!=res.get('pose'):raise ValueError('Pickup pose changed')
 digest=pose_digest(r['pose'])
 if c.get('framing')!='medium-actor-grip-v1' or not vec(c.get('position'),3) or c.get('target')!=[.1,1.13,.34] or not isinstance(c.get('tableCorners'),list) or len(c['tableCorners'])!=4 or not all(vec(v,3) and abs(v[0])<=.92 and abs(v[1])<=.96 and -1<=v[2]<=1 for v in [c.get('head'),c.get('hand'),c.get('carton'),*c['tableCorners']]) or not integer(res.get('triangles')) or res['triangles']<100000:raise ValueError('Pickup medium subject/framing mismatch')
 return {**r,'pose':digest,'poseValues':r['pose'],'camera':c,'triangles':res['triangles']}
def verify_compact(q,i,offset,r,m):
 row={k:v for k,v in r.items() if k not in ('pose','poseValues','camera','triangles')};row['pose']=r.get('poseValues');hip=row.get('hip')
 if not vec(hip,3):raise ValueError('Invalid pickup hip')
 res={'actor':m['actor'],'modelSha256':m['modelSha256'],'donorSha256':m['donorSha256'],'pickup':row,'pose':row['pose'],'pos':dict(zip('xyz',hip)),'cameraProof':r.get('camera'),'triangles':r.get('triangles')}
 if verify_row(q,i,offset,res,m)!=r:raise ValueError('Persisted pickup frame differs')
 return r
def verify_step(a,b):
 if b['outputFrame']!=a['outputFrame']+1 or math.dist(a['hip'],b['hip'])>.03 or math.dist(a['leftWrist'],b['leftWrist'])>.11 or math.dist(a['object']['pos'],b['object']['pos'])>.11:raise ValueError('Pickup pose/clock/attachment discontinuity')
