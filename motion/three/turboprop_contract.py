"""Independent visual kinematics/GLB geometry proof, not aerodynamic certification."""
import json,math,hashlib,sys
from pathlib import Path
SHA='d834371b2c9a0da897fa9bf0ced0e5b0f3590953dff60d1aa07bb33ce9fd887e'
CONTROLS=['propeller_L','propeller_R','aileron_L','aileron_R','elevator_L','elevator_R','rudder']
DOORS=['gear_door_main_L','gear_door_main_R','gear_door_nose_L','gear_door_nose_R']
VERSION='tevy-regional-turboprop-v1'
# Independently read source node quaternion values from exact GLB metadata.
REST={
'propeller_L':[0,0,0,1],'propeller_R':[0,0,0,1],
'aileron_L':[-.00018482340965420008,-.012433052062988281,.014862699434161186,.9998122453689575],
'aileron_R':[-.014862697571516037,-.9998122453689575,.00018482415180187672,.01243310235440731],
'elevator_L':[0,.031123654916882515,0,.9995155930519104],
'elevator_R':[0,.9995155930519104,0,.03112369403243065],
'rudder':[.3610242009162903,.6079980134963989,.3610241115093231,.6079980134963989],
'gear_door_main_L':[0,-.7071067094802856,0,.7071068286895752],
'gear_door_main_R':[0,.7071067094802856,0,.7071068286895752],
'gear_door_nose_L':[0,-.7071067094802856,0,.7071068286895752],
'gear_door_nose_R':[0,.7071067094802856,0,.7071068286895752],
}
def num(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return math.sqrt(dot(a,a))
def mul(a,b):
 x,y,z,w=a;X,Y,Z,W=b
 return [w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z]
def axis(i,a):
 q=[0.,0.,0.,math.cos(a/2)];q[i]=math.sin(a/2);return q
def qerr(a,b):
 if len(a)!=4 or len(b)!=4 or not all(num(v) for v in a+b):raise ValueError('Malformed quaternion')
 return 2*math.acos(min(1,abs(dot(a,b)/(norm(a)*norm(b)))))
def verify_pose(row):
 t=row.get('tick')
 if not isinstance(t,int) or not 0<=t<=300 or abs(t/60-row['t'])>1e-8:raise ValueError('Broken tick')
 if row.get('sha')!=SHA or row.get('version')!=VERSION or row.get('triangles')!=64325 or not 27.2<row['sourceSize'][0]<27.3 or not 8.05<row['sourceSize'][1]<8.07 or not 27.2<row['sourceSize'][2]<27.3:raise ValueError('Wrong exact aircraft geometry')
 if abs(row['bank'])>.067 or abs(row['pitch'])>.017 or row.get('visibleCruiseGear') is not False or row.get('maxPivotDelta',1)>1e-8:raise ValueError('Invalid cinematic pose')
 if any(abs(a-b)>1e-8 for a,b in zip(row['position'],[row['x'],row['y'],row['z']])):raise ValueError('Aircraft root mismatch')
 root=mul(mul(axis(1,row['yaw']),axis(0,row['pitch'])),axis(2,row['bank']))
 errors=[qerr(row['quaternion'],root)]
 for k in CONTROLS:
  i=2 if k.startswith('propeller_') else 0
  errors.append(qerr(row['actual'][k],mul(REST[k],axis(i,row['controls'][k]))))
 for k in DOORS:errors.append(qerr(row['sourceDoorQuaternions'][k],REST[k]))
 if max(errors)>3e-6:raise ValueError('Actual moving pivot or closed gear-door pose changed '+str(max(errors)))
 return max(errors)
def verify_step(a,b):
 if b['tick']!=a['tick']+1 or abs(math.hypot(b['x']-a['x'],b['z']-a['z'])-b['speed']/60)>1e-8:raise ValueError('Flight translation not finite/continuous')
 if abs(b['y']-a['y'])>.011:raise ValueError('Vertical jump')
 if abs(b['controls']['propeller_L']+b['controls']['propeller_R'])>1e-8:raise ValueError('Rotor directions inconsistent')
def digest(row):
 verify_pose(row)
 return hashlib.sha256(json.dumps([row['tick'],*[round(x*1e6) for x in row['position']],*[round(q*1e6) for q in row['quaternion']],*[round(v*1e6) for k in CONTROLS for v in row['actual'][k]]],separators=(',',':')).encode()).hexdigest()
def verify_sample(row):
 err=verify_pose(row)
 if row.get('actualGroundRay') is not True or row.get('worldClearance',0)<200 or row.get('cameraClearance',0)<200 or row.get('renderTriangles',0)<100000:raise ValueError('Missing actual terrain/visibility')
 return err
def verify_directory(root):
 root=Path(root);seen=set();stats=[]
 for p in sorted(root.glob('*_ticks.json')):
  seed=int(p.name.split('_')[0]);rows=json.loads(p.read_text());frames=json.loads(p.with_name(f'{seed}_frames.json').read_text())
  assert len(rows)==301 and len(frames)==5
  err=max(verify_pose(r) for r in rows)
  for a,b in zip(rows,rows[1:]):verify_step(a,b)
  for f in frames:
   verify_sample(f);assert digest(f)==digest(rows[f['frame']*2])
   sha=hashlib.sha256((root/f"{seed}_{f['frame']}.jpg").read_bytes()).hexdigest();assert sha not in seen;seen.add(sha)
  stats.append({'seed':seed,'ticks':len(rows),'distance_m':round(math.hypot(rows[-1]['x']-rows[0]['x'],rows[-1]['z']-rows[0]['z']),5),'max_actual_quaternion_error_rad':err,'max_pivot_displacement_m':max(r['maxPivotDelta'] for r in rows),'min_actual_terrain_clearance_m':min(r['worldClearance'] for r in frames),'frames':len(frames),'render_triangles':frames[0]['renderTriangles']})
 assert len(seen)==10 and len(stats)==2
 return stats
if __name__=='__main__':
 print(json.dumps(verify_directory(sys.argv[1]),indent=2))

def verify_meta(meta):
 if not isinstance(meta,dict) or meta.get('sha')!=SHA or meta.get('aircraftVersion')!=VERSION or meta.get('triangles')!=64325 or meta.get('actor') is not None or not isinstance(meta.get('seed'),int) or not 0<=meta['seed']<=0xffffffff or not isinstance(meta.get('world'),str):raise ValueError('Invalid exact civilian aircraft route assets')
 return (SHA,VERSION,64325,meta['seed'],meta['world'])

def validate_frame(row,f):
 if not isinstance(row,dict) or row.get('frame')!=f or not isinstance(row.get('steps'),list):raise ValueError('Missing aircraft frame evidence')
 expected=[0] if f==0 else [2*f-1,2*f]
 rows=row['steps']
 if [r.get('tick') for r in rows]!=expected or row.get('pose')!=digest(rows[-1]):raise ValueError('Aircraft tick or digest mismatch')
 for r in rows:verify_pose(r)
 if f:
  verify_step(rows[0],rows[1])
 else:
  if abs(rows[0]['x'])>1e-8 or abs(rows[0]['z']+340)>1e-8:raise ValueError('Wrong aircraft initial pose')
 return row

def render_row(q,f,res,meta):
 verify_meta(meta)
 if res.get('seed')!=q['layout'] or res.get('frame')!=f or res.get('world')!=meta['world'] or res.get('actor') is not None:raise ValueError('Aircraft scene/identity mismatch')
 verify_sample(res)
 rows=res.get('stepEvidence')
 if not isinstance(rows,list) or not rows or digest(res)!=digest(rows[-1]):raise ValueError('Missing actual native aircraft draw state')
 row={'frame':f,'steps':rows,'pose':digest(rows[-1]),'worldClearance':res['worldClearance'],'cameraClearance':res['cameraClearance']}
 validate_frame(row,f)
 if any(abs(res.get('pos',{}).get(k,float('inf'))-rows[-1][k])>1e-7 for k in ('x','y','z')):raise ValueError('Aircraft render root mismatch')
 return row
