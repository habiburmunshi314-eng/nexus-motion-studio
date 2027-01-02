"""Pinned already-seated adult idle. Four-second source range only; no sit/stand
transition, kneeling, arbitrary furniture, full contact physics or likeness."""
from pathlib import Path
import json,hashlib,math,re
PINS=json.loads(Path(__file__).with_name('rocketbox_pins.json').read_text())
SEAT_VERSION='rocketbox-seat-v1'
POSE_LENGTH=567
APPROVED={
 'Male_Adult_01':{'chairTop':.4460785816993832,'hipZ':-.4604492187534236,'samples':{'left':197,'right':199,'seat':430},'source':{'sit_down_chair':(2.9000000953674316,56),'sit_chair_idle':(36.099998474121094,57),'stand_up_chair':(2.5,55)}},
 'Female_Adult_01':{'chairTop':.47708300517427615,'hipZ':-.45361328125353103,'samples':{'left':175,'right':170,'seat':313},'source':{'sit_down_chair':(4.900000095367432,60),'sit_chair_idle':(33.233333587646484,61),'stand_up_chair':(3.3333332538604736,57)}}}
def integer(x):return type(x) is int
def number(x):return type(x) in (int,float) and math.isfinite(x)
def bound(x,a,b):return number(x) and a<=x<=b
def vec(x,n):return isinstance(x,list) and len(x)==n and all(number(v) for v in x)
def near(x,v,e=1e-6):return number(x) and abs(x-v)<=e
def eligible_seat(q):
 a=q.get('actor_profile');asset=q.get('rocketbox_asset');r=PINS['models'].get(asset);n=q.get('rocketbox_frames');g=q.get('rocketbox_group');start=q.get('start');count=q.get('frames')
 return bool(q.get('rocketbox_version')==SEAT_VERSION and q.get('rocketbox_clip')=='seat_idle' and asset in APPROVED and 'seat_idle' in PINS['approvedPairs'].get(asset,[]) and q.get('scene')=='forest' and q.get('location')=='forest' and q.get('light')=='day' and q.get('wet') is False and q.get('parked') is True and integer(q.get('crowd_count')) and q['crowd_count']==0 and q.get('action')=='default'
    and not any(q.get(k) for k in ('stationary_version','stationary_track','gait','gait_track','textured_lead','tevy_forest','rocketbox_prop','rocketbox_source_start')) and isinstance(a,dict) and isinstance(a.get('id'),str) and re.fullmatch('[a-f0-9]{16}',a['id']) and integer(a.get('age')) and 18<=a['age']<=65 and a.get('wardrobe')=='modern_neutral' and type(a.get('female')) is bool and ('female' if a['female'] else 'male')==r['sex']
    and integer(q.get('layout')) and 0<=q['layout']<=0xffffffff and integer(n) and 3<=n<=121 and integer(g) and g>=0 and integer(start) and start>=g and integer(count) and 1<=count<=n and start+count<=g+n and q.get('camera') in ('push','arc','pull'))
def seat_world_key(q):
 if not eligible_seat(q):raise ValueError('Unverified already seated route')
 return (SEAT_VERSION,q['layout'],q['rocketbox_group'],q['rocketbox_frames'],q['rocketbox_asset'],'seat_idle',json.dumps(q['actor_profile'],sort_keys=True,separators=(',',':')))
def pose_digest(p):
 if not isinstance(p,list) or len(p)!=POSE_LENGTH or not all(number(v) and v==int(v) and abs(v)<100000000 for v in p):raise ValueError('Invalid actual seated pose')
 return hashlib.sha256(json.dumps([int(v) for v in p],separators=(',',':')).encode()).hexdigest()
def verify_meta(q,m):
 if not eligible_seat(q) or not isinstance(m,dict):raise ValueError('Invalid seated route')
 r=PINS['models'][q['rocketbox_asset']];a=PINS['animations'][r['sex']];s=APPROVED[q['rocketbox_asset']]
 if m.get('actor')!=q['actor_profile']['id'] or m.get('asset')!=q['rocketbox_asset'] or m.get('modelSha256')!=r['sha256'] or m.get('animSha256')!=a['sha256'] or not isinstance(m.get('world'),str) or m.get('clip')!='sit_chair_idle' or m.get('maxFrames')!=121 or m.get('triangles')!=r['triangles'] or m.get('bones')!=80 or not integer(m.get('skinned')) or m['skinned']<2 or not bound(m.get('hipScale'),.9,1.1) or m.get('vertexCounts')!=s['samples']:raise ValueError('Actual seated source actor/rig changed')
 clips=m.get('spec',{})
 if set(clips)!=set(s['source']) or any(not near(clips[c].get('duration'),pair[0]) or clips[c].get('tracks')!=pair[1] or not bound(clips[c].get('maxRestAngle'),0,.025) for c,pair in s['source'].items()):raise ValueError('Actual source seated clips changed')
 chair=m.get('chair',{})
 if not near(chair.get('top'),s['chairTop'],.00002) or not near(chair.get('hipZ'),s['hipZ'],.00002) or not near(chair.get('cx'),0) or not near(chair.get('cz'),chair['hipZ']-.025) or not near(chair.get('backZ'),chair['cz']-.29) or chair.get('w')!=.5 or chair.get('d')!=.4 or chair.get('basis')!='actual final pose underside':raise ValueError('Calibrated seat dimensions changed')
 if m.get('environment')!='woodland-clearing-v1' or m.get('license')!='CC0' or m.get('terrainMeshes')!=3 or m.get('trees')!=48 or m.get('treeTriangles')!=317298 or m.get('grassClusters')!=8500:raise ValueError('Missing approved woodland environment')
 return m
def verify_row(q,i,offset,res,m):
 verify_meta(q,m);n=i+offset;row=res.get('seat',{});cam=res.get('cameraProof',{})
 if not integer(i) or not 0<=i<q['frames'] or offset!=q['start']-q['rocketbox_group'] or row.get('frame')!=n or row.get('name')!='sit_chair_idle' or not near(row.get('t'),n/30) or not 0<=n<=120 or res.get('actor')!=m['actor'] or res.get('modelSha256')!=m['modelSha256'] or res.get('animSha256')!=m['animSha256']:raise ValueError('Seated actor/clock mismatch')
 hip=row.get('hip')
 if not vec(hip,3) or not bound(hip[0],-.035,.035) or not bound(hip[1],.57,.65) or not near(hip[2],m['chair']['hipZ'],.015) or not bound(row.get('dy'),-.026,.026) or res.get('pos')!={'x':hip[0],'y':hip[1],'z':hip[2]}:raise ValueError('Invalid actual seated root')
 foot=row.get('foot',{});gaps=[]
 if set(foot)!=set(('left','right')):raise ValueError('Missing actual sole geometry')
 for f in foot.values():
  p=f.get('point');g=f.get('gap');gy=f.get('groundY')
  if not vec(p,3) or not near(gy,0) or not bound(g,-.001,.035) or not near(p[1]-gy,g):raise ValueError('Shoe ground ray mismatch')
  gaps.append(g)
 if abs(min(gaps))>.001:raise ValueError('No grounded supporting sole')
 s=row.get('seat',{});p=s.get('point');chair=m['chair']
 if not vec(p,3) or abs(p[0]-chair['cx'])>.251 or abs(p[2]-chair['cz'])>.201 or not near(s.get('seatY'),chair['top']) or not bound(s.get('gap'),-.006,.006) or not near(p[1]-s['seatY'],s['gap']) or not integer(s.get('samples')) or not integer(s.get('contact')) or not 3<=s['contact']<=s['samples']<=m['vertexCounts']['seat'] or not bound(s.get('penetration'),0,.006) or s.get('backHits')!=0 or s.get('hardHits')!=[0]*7:raise ValueError('Actual calibrated seat support or hard-chair intersection failure')
 if row.get('pose')!=res.get('pose'):raise ValueError('Changed actual seated pose')
 digest=pose_digest(row.get('pose'))
 if not vec(cam.get('position'),3) or cam.get('target')!=[0,.92,hip[2]+.17] or cam.get('visibleBones')!=80 or not bound(cam.get('maxBoneX'),0,.83) or not bound(cam.get('maxBoneY'),0,.9) or not integer(res.get('triangles')) or res['triangles']<100000:raise ValueError('Seated view geometry/framing invalid')
 return {**row,'poseValues':row['pose'],'pose':digest,'camera':cam,'triangles':res['triangles']}
def verify_compact(q,i,offset,r,m):
 row={k:v for k,v in r.items() if k not in ('pose','poseValues','camera','triangles')};row['pose']=r.get('poseValues');hip=row.get('hip')
 if not vec(hip,3):raise ValueError('Invalid seated hip')
 res={'actor':m['actor'],'modelSha256':m['modelSha256'],'animSha256':m['animSha256'],'seat':row,'pose':row['pose'],'pos':dict(zip('xyz',hip)),'cameraProof':r.get('camera'),'triangles':r.get('triangles')}
 if verify_row(q,i,offset,res,m)!=r:raise ValueError('Persisted seated frame differs')
 return r
def verify_step(a,b):
 if b['frame']!=a['frame']+1 or math.dist(a['hip'],b['hip'])>.009:raise ValueError('Seated pose clock/root discontinuity')
 ap=a.get('poseValues',a['pose']);bp=b.get('poseValues',b['pose'])
 for i in range(80):
  q=ap[7*i+3:7*i+7];r=bp[7*i+3:7*i+7]
  if math.hypot(*q)<9000 or math.hypot(*r)<9000 or 2*math.acos(min(1,abs(sum(x*y for x,y in zip(q,r))/(math.hypot(*q)*math.hypot(*r)))))>.18:raise ValueError('Seated rendered bone seam discontinuity')
