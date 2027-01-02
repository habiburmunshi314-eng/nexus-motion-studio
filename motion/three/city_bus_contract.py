"""Independent actual Tevy bus mesh/road cinematic kinematics verification.
No mechanically accurate suspension or traffic simulation claim.
"""
import json,math,hashlib,sys
from pathlib import Path
PINS=json.loads((Path(__file__).resolve().parent/'city_bus_pins.json').read_text())
SHA=PINS['non-step-city-bus']['sha256']
VERSION='tevy-non-step-city-bus-v1'
IDS=['FL','FR','RL','RR']
REST={'FL':[0,0,0,1],'FR':[0,-1,0,7.549790126404332e-08],'RL':[0,0,0,1],'RR':[0,-1,0,4.371138828673793e-08]}
STEERING_REST=[-.19080901145935059,0,0,.9816272854804993]
def num(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def near(a,b,tol=1e-7):return num(a) and num(b) and abs(a-b)<=tol
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def mul(a,b):
 x,y,z,w=a;X,Y,Z,W=b
 return [w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z]
def axis(i,a):
 q=[0.,0.,0.,math.cos(a/2)];q[i]=math.sin(a/2);return q
def qerr(a,b):
 if not isinstance(a,list) or len(a)!=4 or len(b)!=4 or not all(num(v) for v in a+b):raise ValueError('Malformed quaternion')
 return 2*math.acos(min(1,abs(dot(a,b)/(norm(a)*norm(b)))))
def provenance(meta):
 p=meta.get('modelProvenance',{})
 if set(p)!=set(PINS) or any(p[k]!={'sha':r['sha256'],'triangles':r['triangles']} for k,r in PINS.items()):raise ValueError('Missing exact bus/urban GLB set')
 if any(not isinstance(meta.get(k),int) or meta[k]<v for k,v in (('buildings',6),('lamps',10),('trees',10),('shelters',1))):raise ValueError('Missing actual urban scenery')
 return tuple((k,p[k]['sha'],p[k]['triangles']) for k in sorted(p))
def verify_pose(r):
 n=r.get('tick')
 if not isinstance(n,int) or not 0<=n<=300 or not near(r['t'],n/60) or not near(r['s'],r['speed']*r['t']) or not near(r['theta'],r['s']/r['turnR']):raise ValueError('Bus timeline mismatch')
 if r.get('sha')!=SHA or r.get('version')!=VERSION or r.get('sourceTriangles')!=36395 or any(abs(x-y)>.12 for x,y in zip(r['sourceDimensions'],[3.05,3.05,11.39])):raise ValueError('Wrong exact bus mesh')
 R=r['turnR'];theta=r['theta'];seed=r['seed']
 if R!=48+seed%9 or not near(r['speed'],6.4+(seed%5)*.14):raise ValueError('Wrong original route seed')
 root=[R*(1-math.cos(theta)),r['heave'],R*math.sin(theta)]
 if any(not near(a,b) for a,b in zip(root,r['actualRoot'])) or any(not near(a,b) for a,b in zip(root,r['position'])):raise ValueError('Bus body root mismatch')
 qe=qerr(r['actualQuaternion'],mul(mul(axis(1,theta),axis(0,r['pitch'])),axis(2,r['roll'])))
 ws=r.get('wheels',[]);targets=r.get('targets',[])
 if [w.get('id') for w in ws]!=IDS or [w.get('id') for w in targets]!=IDS:raise ValueError('Missing authored wheels')
 errors=[qe]
 for w,a in zip(ws,targets):
  id=w['id'];side=1 if id.endswith('L') else -1;front=id.startswith('F')
  lat=side*(1.03 if front else .905);long=5.5 if front else 0
  Rw=math.hypot(R-lat,long);steer=math.atan2(long,R-lat);arc=theta*Rw;angle=side*arc/.42
  expected=[root[0]+lat*math.cos(theta)+long*math.sin(theta),root[2]-lat*math.sin(theta)+long*math.cos(theta)]
  if any(not near(x,y) for x,y in [(w['steer'],steer),(w['arc'],arc),(w['angle'],angle),(a['x'],expected[0]),(a['z'],expected[1]),(a['spin'],angle)]) or math.hypot(w['hub'][0]-expected[0],w['hub'][2]-expected[1])>.025:raise ValueError('Actual wheel arc/steering mismatch')
  if not .416<=w['sourceTreadRadius']<=.424 or not isinstance(w['treadVertices'],int) or w['treadVertices']<25 or abs(w['treadGap'])>.0015 or abs(w['travel'])>.075 or not near(w['contact'][1]-w['roadY'],w['treadGap']) or abs(w['lateral'])>4.2:raise ValueError('Actual tyre contact or suspension outside road')
  errors.append(qerr(w['actualWheel'],mul(REST[id],axis(0,angle))))
  if front:errors.append(qerr(w['actualSteer'],axis(1,steer)))
  elif w['actualSteer'] is not None:raise ValueError('Unexpected rear steering')
  expectedSource=[lat,.42,long]
  if any(abs(x-y)>1e-5 for x,y in zip(w['sourceHub'],expectedSource)):raise ValueError('Authored hub mismatch')
 sw=(targets[0]['steer']+targets[1]['steer'])*2
 errors.append(qerr(r['actualSteeringWheel'],mul(STEERING_REST,axis(1,sw))))
 if r.get('doorPoses')!=[{'name':k,'q':[0,0,0,1]} for k in ('door_front_a','door_front_b','door_mid','door_rear')]:raise ValueError('Moving bus doors not closed')
 if max(errors)>3e-6:raise ValueError('Actual pivot rotation failed '+str(max(errors)))
 return max(errors)
def verify_step(a,b):
 if b['tick']!=a['tick']+1 or not near(b['s']-a['s'],b['speed']/60):raise ValueError('Incomplete fixed bus tick')
 ay=66*(b['targetHeave']-a['heave'])-11*a['vy'];aa=54*(b['targetPitch']-a['pitch'])-9*a['omega']
 if not near(b['vy'],a['vy']+ay/60) or not near(b['heave'],a['heave']+b['vy']/60) or not near(b['omega'],a['omega']+aa/60) or not near(b['pitch'],a['pitch']+b['omega']/60):raise ValueError('Body spring state discontinuity')
 for u,v in zip(a['wheels'],b['wheels']):
  if not near(abs(v['angle']-u['angle'])*.42,v['arc']-u['arc']):raise ValueError('Wheel rotation distance discontinuity')
def digest(row):
 verify_pose(row)
 vals=[row['tick'],*[round(v*1e6) for v in row['actualRoot']],*[round(v*1e6) for v in row['actualQuaternion']]]
 for w in row['wheels']:vals.extend(round(v*1e6) for v in w['hub']+w['actualWheel']+[w['travel']])
 return hashlib.sha256(json.dumps(vals,separators=(',',':')).encode()).hexdigest()
def verify_meta(meta):
 sig=provenance(meta)
 if meta.get('version')!=VERSION or meta.get('sourceTriangles')!=36395 or meta.get('actor') is not None or not isinstance(meta.get('seed'),int) or not isinstance(meta.get('world'),str):raise ValueError('Invalid bus route metadata')
 return sig+(meta['seed'],meta['world'])
def validate_frame(row,f):
 if not isinstance(row,dict) or row.get('frame')!=f or not isinstance(row.get('steps'),list):raise ValueError('Missing bus frame evidence')
 expected=[0] if f==0 else [2*f-1,2*f];rows=row['steps']
 if [r.get('tick') for r in rows]!=expected or row.get('pose')!=digest(rows[-1]):raise ValueError('Bus frame/tick evidence mismatch')
 for r in rows:verify_pose(r)
 if f:verify_step(rows[0],rows[1])
 return row
def render_row(q,f,res,meta):
 verify_meta(meta)
 if res.get('seed')!=q['layout'] or res.get('frame')!=f or res.get('world')!=meta['world'] or res.get('actor') is not None or provenance(res)!=provenance(meta) or res.get('triangles',0)<100000:raise ValueError('Wrong actual city bus scene')
 rows=res.get('stepEvidence')
 if not isinstance(rows,list) or not rows or digest(res)!=digest(rows[-1]):raise ValueError('Missing bus actual step data')
 row={'frame':f,'steps':rows,'pose':digest(rows[-1])};validate_frame(row,f)
 if any(not near(res['pos'][k],rows[-1]['position'][i]) for i,k in enumerate(('x','y','z'))):raise ValueError('Rendered bus root mismatch')
 return row
def verify_directory(root):
 root=Path(root);seen=set();stats=[]
 for p in sorted(root.glob('*_ticks.json')):
  seed=int(p.name.split('_')[0]);rows=json.loads(p.read_text());frames=json.loads(p.with_name(f'{seed}_frames.json').read_text())
  assert len(rows)==301 and len(frames)==5
  error=max(verify_pose(r) for r in rows)
  for r,s in zip(rows,rows[1:]):verify_step(r,s)
  for r in frames:
   assert digest(r)==digest(rows[r['frame']*2]);provenance(r)
   sha=hashlib.sha256((root/f"{seed}_{r['frame']}.jpg").read_bytes()).hexdigest();assert sha not in seen;seen.add(sha)
  stats.append({'seed':seed,'ticks':len(rows),'frames':len(frames),'distance_m':rows[-1]['s'],'maxActualQuaternionErrorRad':error,'maxTreadGapM':max(abs(w['treadGap']) for r in rows for w in r['wheels']),'maxSuspensionVisualTravelM':max(abs(w['travel']) for r in rows for w in r['wheels']),'maxSteerRad':max(w['steer'] for r in rows for w in r['wheels']),'renderTriangles':frames[0]['triangles'],'buildingCount':frames[0]['buildings']})
 assert len(seen)==10 and len(stats)==2;return stats
if __name__=='__main__':print(json.dumps(verify_directory(sys.argv[1]),indent=2))
