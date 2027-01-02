"""Independent validation of straight civilian rail scene preview.
No simulated curve, braking, derailment, or certified dynamics claim.
"""
import hashlib,json,math
PINS=['e28354896275f750d8bb7f40f4fbbd11ea5830e15867fa8e7e8db2c717cfd476','1788d781807643fd1ad50f7bca4352335ba5a662356d5d443dc4f5cdc1f5b8a8','21f1a3025dc722c7463e67c0113cc7fbe1c2254606065e50de91d33d34e412ae']
RADII=[.94,.94,.94,.47,.47,.56,.50,.50,.50,.50]
def num(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def almost(a,b,tol=1e-6):return num(a) and num(b) and abs(a-b)<=tol
def verify_track(probes):
 tops=[p for p in probes if abs(p['x'])==.75]
 if len(tops)<14 or not all(almost(p['y'],.636,.0001) for p in tops):raise ValueError('Actual rail head height mismatch')
 return len(tops),max(abs(p['y']-.636) for p in tops)
def pose(row):
 t=row.get('tick');dist=row.get('distance');v=row.get('speed')
 if not isinstance(t,int) or not 0<=t<=300 or not num(dist) or not 0<=dist<=27 or not num(v) or not 4<=v<=7 or not almost(row.get('time'),t/60) or not almost(row.get('theta'),dist/.94):raise ValueError('Invalid rail tick')
 pull=row.get('pull');res=row.get('resistance')
 if not num(pull) or not 0<pull<=min(140000,1200000/max(v,.5),65000*9.81*.3) or not num(res) or not 5000<=res<=6500:raise ValueError('Invalid tractive force')
 wheels=row.get('wheels',[])
 if len(wheels)!=10:raise ValueError('Missing actual wheel nodes')
 for w,r in zip(wheels,RADII):
  c=w.get('center',[])
  if len(c)!=3 or not all(num(x) for x in c) or abs(c[0])>1e-6 or not almost(c[1]-r,.636) or not almost(w.get('radius'),r) or not almost(w.get('angle'),dist/r) or not almost(w.get('treadGap'),0):raise ValueError('Wheel/rail pose mismatch')
 rods=row.get('rod',[])
 if len(rods)!=2 or [r.get('side') for r in rods]!=['L','R'] or not all(almost(r['length'],r['actual']) and almost(r['pinError'],0) and 2.4<r['cross']<3.5 for r in rods):raise ValueError('Rod length failed')
 return hashlib.sha256(json.dumps([t,round(dist*1e6),round(v*1e6),*[round(w['angle']*1e6) for w in wheels],*[round(r['cross']*1e6) for r in rods]],separators=(',',':')).encode()).hexdigest()
def verify_ticks(rows):
 if not rows or [r.get('tick') for r in rows]!=list(range(len(rows))):raise ValueError('Incomplete fixed tick timeline')
 for i,r in enumerate(rows):
  pose(r)
  if i:
   p=rows[i-1]
   if not almost(r['distance']-p['distance'],r['speed']/60,1e-9) or not almost(r['speed']-p['speed'],(r['pull']-r['resistance'])/180000/60,1e-9):raise ValueError('Fixed tick integration mismatch')
 return {'ticks':len(rows),'distance':rows[-1]['distance'],'speed':rows[-1]['speed'],'max_tread_gap':max(abs(w['treadGap']) for r in rows for w in r['wheels']),'max_rod_error':max(r['pinError'] for q in rows for r in q['rod'])}
if __name__=='__main__':
 import sys
 from pathlib import Path
 d=Path(sys.argv[1])
 for tick in sorted(d.glob('*_ticks.json')):
  rows=json.loads(tick.read_text());frames=json.loads(tick.with_name(tick.name.replace('_ticks','_frames')).read_text())
  assert len(rows)==301 and len(frames)==5
  print(tick.name,verify_ticks(rows),verify_track(frames[0]['railProbes']))

def verify_rig_mesh(rows):
    if len(rows)!=10:raise ValueError('Incomplete actual source mesh rig')
    total=0;gaps=[]
    for r in rows:
        rays=r.get('contacts',[])
        if len(rays)!=24 or any(not num(a.get('y')) or abs(abs(a.get('x',0))-.75)>1e-8 for a in rays):raise ValueError('Missing wheel tread ray')
        for a in rays:
            gap=a['y']-.6360028575342174
            if not -.001<=gap<=.003:raise ValueError('Actual wheel tread not riding rail')
            gaps.append(gap);total+=1
    return {'rays':total,'min_gap_m':min(gaps),'max_gap_m':max(gaps)}

WHEEL_NAMES=['driver1','driver2','driver3','wheelset_1','wheelset_2','wheelset_3','tender_wheelset_1','tender_wheelset_2','tender_wheelset_3','tender_wheelset_4']
WHEEL_Z=[1.399999976158142,-.800000011920929,-3,5.474999904632568,3.525000095367432,-5.25,-8.174257612228395,-10.074257612228395,-12.974257612228395,-14.874257612228395]

def verify_meta(meta):
 if meta.get('pins')!=PINS or meta.get('actor') is not None or not isinstance(meta.get('seed'),int) or not almost(meta.get('offset'),-11.474257564544677,1e-4):raise ValueError('Missing exact steam railway source assets/consist')
 n,e=verify_track(meta.get('railProbes',[]))
 trees=meta.get('treeMetrics',{})
 if not isinstance(trees.get('tevyTrees'),int) or trees['tevyTrees']<100 or trees.get('tevyAnchorError',1)>.026 or trees.get('tevyWindVertices',0)<10000:raise ValueError('Missing textured forest scenery evidence')
 return (tuple(PINS),n,round(e,9),round(meta['offset'],6),trees['tevyTrees'],tuple(trees.get('tevyLODs',[])),meta['seed'],meta['world'])

def native_pose(row):
 sig=pose(row);dist=row['distance'];theta=row['theta']
 for i,(w,z) in enumerate(zip(row['wheels'],WHEEL_Z)):
  if w['name']!=WHEEL_NAMES[i] or not almost(w['center'][2],dist-10+z,1e-5):raise ValueError('Actual longitudinal wheel rig mismatch')
 for r in row['rod']:
  dy=-.233345;dz=.233345 if r['side']=='L' else -.233345
  yy=dy*math.cos(theta)-dz*math.sin(theta);zz=dy*math.sin(theta)+dz*math.cos(theta)
  base_z=3.1259799 if r['side']=='L' else 2.65928936
  length=math.hypot(base_z-(-.8+dz),dy);pin_z=-.8+zz
  cross=pin_z+math.sqrt(length*length-yy*yy)
  angle=math.atan2(yy,cross-pin_z)-math.atan2(dy,base_z-(-.8+dz))
  delta=r.get('meshCouplingDelta',[])
  if not almost(r.get('meshCross'),cross) or not almost(r.get('meshAngle'),angle) or len(delta)!=2 or not almost(delta[0],yy-dy) or not almost(delta[1],zz-dz):raise ValueError('Actual animated rod rig differs from target')
 return sig

def rail_frame_row(q,n,res,meta):
 verify_meta(meta)
 if res.get('seed')!=q['layout'] or res.get('frame')!=n or res.get('world')!=meta['world'] or res.get('actor') is not None or res.get('triangles',0)<100000:raise ValueError('Native railway scene mismatch')
 rows=res.get('stepEvidence')
 if not isinstance(rows,list) or not rows or native_pose(res.get('evidence',{}))!=native_pose(rows[-1]):raise ValueError('Wrong rendered railway pose')
 row={'frame':n,'steps':rows,'pose':native_pose(rows[-1])}
 validate_frame(row,n)
 if not almost(res.get('pos',{}).get('z'),rows[-1]['distance']-10):raise ValueError('Train root mismatch')
 return row

def validate_frame(row,n):
 if not isinstance(row,dict) or row.get('frame')!=n or not isinstance(row.get('steps'),list):raise ValueError('Missing rail frame')
 expected=[0] if n==0 else [n*2-1,n*2]
 steps=row['steps']
 if [s.get('tick') for s in steps]!=expected or any(not native_pose(s) for s in steps) or row.get('pose')!=native_pose(steps[-1]):raise ValueError('Incomplete rail physics ticks')
 if n==0 and (not almost(steps[0]['distance'],0) or not almost(steps[0]['speed'],4)):raise ValueError('Wrong initial train state')
 if n:validate_step(steps[0],steps[1])
 return row

def validate_step(prev,cur):
 if cur['tick']!=prev['tick']+1 or not almost(cur['distance']-prev['distance'],cur['speed']/60,1e-9) or not almost(cur['speed']-prev['speed'],(cur['pull']-cur['resistance'])/180000/60,1e-9):raise ValueError('Rail physics continuity failed')

