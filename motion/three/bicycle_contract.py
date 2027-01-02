"""Independent deterministic wheel, crank, actual IK and skinned contact gate."""
import math,json,hashlib,sys
from pathlib import Path
AS=1.1;BS=.92;R=.336*BS;SPEED=4.8;GEAR=2.8
def near(a,b,tol=1e-6):return type(a) in (int,float) and math.isfinite(a) and abs(a-b)<=tol
def norm(a):return math.sqrt(sum(v*v for v in a))
def distance(a,b):return norm([x-y for x,y in zip(a,b)])
def axis(a):return [math.sin(a/2),0,0,math.cos(a/2)]
def error(a,b):return 2*math.acos(min(1,abs(sum(x*y for x,y in zip(a,b)))/(norm(a)*norm(b))))
def verify_pose(r):
 n=r['tick'];t=n/60;dist=t*SPEED;z=dist-9;wh=dist/R;cr=wh/GEAR
 if type(n) is not int or not 0<=n<=300 or not all(near(x,y) for x,y in zip([r['t'],r['dist'],r['wh'],r['cr'],r['actorHeight'],r['bikeScale']],[t,dist,wh,cr,1.688*AS,BS])):raise ValueError('Bicycle distance/crank relation')
 if not all(near(x,y)for x,y in zip(r['hips'],[1.7,.916,z-.19])):raise ValueError('Bicycle rider seat trajectory')
 if len(r['wheelGap'])!=2 or max(abs(x)for x in r['wheelGap'])>.002:raise ValueError('Wheel tread clearance mismatch')
 if r['seatSamples']<25 or r['seatGap'] is None or not -.005<=r['seatGap']<=.023:raise ValueError('Rider seat reference proximity')
 qerr=max(error(r['pose'][k],axis(wh if k.startswith('wheel')else cr))for k in ('wheel_F','wheel_R','cranks'))
 if qerr>1e-6:raise ValueError('Wheel/crank actual pivot')
 for side,sign in [('L',1),('R',-1)]:
  p=r['pedals'][side];h=r['hands'][side];pz=-sign*.1725
  expected=[1.7+sign*.133*BS,(.266-pz*math.sin(cr)+.014)*BS,z+pz*math.cos(cr)*BS]
  ankle=[expected[0]-sign*.014*AS,expected[1]+.0768*AS,expected[2]-.082*AS]
  grip=[1.7+sign*.207*BS,.923*BS,z+.536*BS];wrist=[grip[0],grip[1]-.019*AS,grip[2]-.062*AS]
  if distance(p['pedal'],expected)>1e-6 or distance(p['ankle'],ankle)>1e-6 or distance(h['wrist'],wrist)>1e-6 or distance(h['grip'],grip)>1e-6:raise ValueError('Actual articulated pedaling/grip target')
  if not near(distance(p['joint'],p['ankle']),.3995351195*AS,1e-6) or not near(distance(h['joint'],h['wrist']),.2371399701*AS,1e-6):raise ValueError('Actual limb length changed')
  if p['gap']>1e-6 or h['gap']>1e-6 or p['soleSamples']<4 or p['soleGap'] is None or abs(p['soleGap'])>.005 or h['palmSamples']<10 or h['palmDistance']>.018 or error(p['pedalQ'],[0,0,0,1])>1e-6:raise ValueError('Actual contact or pedal leveling failed')
 return qerr
def verify_step(a,b):
 if b['tick']!=a['tick']+1 or not near(b['dist']-a['dist'],SPEED/60) or not near((b['wh']-a['wh'])*R,SPEED/60):raise ValueError('Bicycle tick discontinuity')
def verify_directory(root):
 root=Path(root);stats=[];seen=set()
 for p in sorted(root.glob('*_ticks.json')):
  seed=int(p.name.split('_')[0]);rows=json.loads(p.read_text());frames=json.loads(p.with_name(f'{seed}_frames.json').read_text())
  assert len(rows)==301 and len(frames)==5
  qerr=max(verify_pose(r)for r in rows)
  for a,b in zip(rows,rows[1:]):verify_step(a,b)
  for r in frames:
   assert all(r[k]==rows[2*r['frame']][k]for k in ('tick','hips','wheelGap','pedals','hands','pose','seatGap'))
   b=(root/f"{seed}_{r['frame']}.jpg").read_bytes();assert b[:2]==b'\xff\xd8';sha=hashlib.sha256(b).hexdigest();assert sha not in seen;seen.add(sha)
  stats.append({'seed':seed,'frames':len(frames),'ticks':len(rows),'distance_m':rows[-1]['dist'],'maxPivotErrorRads':qerr,'maxWheelGapM':max(abs(v)for r in rows for v in r['wheelGap']),'maxSoleGapM':max(abs(r['pedals'][s]['soleGap'])for r in rows for s in ('L','R')),'maxPalmGapToGripCenterM':max(r['hands'][s]['palmDistance']for r in rows for s in ('L','R')),'seatReferenceMinM':min(r['seatGap']for r in rows),'seatReferenceMaxM':max(r['seatGap']for r in rows),'maxIKErrorM':max(r[group][s]['gap']for r in rows for group in ('pedals','hands')for s in ('L','R'))})
 assert len(stats)==2 and len(seen)==10
 return stats
if __name__=='__main__':print(json.dumps(verify_directory(sys.argv[1]),indent=2))
PINS=json.loads((Path(__file__).resolve().parent/'bicycle_pins.json').read_text())
FOREST_SHA='9efe74b541dc68232b029e750013d83c7160960683712d536103670c41c89525'
def verify_landscape(land):
 if land.get('tevyTrees',0)<200 or len(land.get('tevyLODs',[]))!=3 or not all(land['tevyLODs']) or land.get('tevyFerns',0)<25 or land.get('grass',0)<8000 or not near(land.get('tevyAnchorError'),.025,.001) or set(land.get('tevySpecies',[]))!={'european-beech','scots-pine','silver-birch'}:raise ValueError('Missing exact rich roadside vegetation/terrain proof')
 return tuple(land['tevyLODs'])+(land['tevyTrees'],land['tevyFerns'],land['grass'])
def verify_meta(meta):
 if meta.get('forestManifestSHA')!=FOREST_SHA:raise ValueError('Changed exact forest manifest')
 land=verify_landscape(meta.get('landscape',{}))
 if meta.get('sourceShas')!={n:r['sha256']for n,r in PINS.items()} or meta.get('sourceTriangles')!={n:r['triangles']for n,r in PINS.items()} or meta.get('rider_source')!='tevy-cyclist-v1-lod0' or not near(meta.get('riderHeight'),1.688*AS) or not near(meta.get('bikeScale'),BS) or meta.get('actor') is not None or type(meta.get('seed')) is not int or not isinstance(meta.get('world'),str):raise ValueError('Missing exact standalone illustrative cyclist model identity')
 return tuple((n,r['sha256'])for n,r in sorted(PINS.items()))+(meta['seed'],meta['world'],land)
def digest(r):
 verify_pose(r)
 vals=[r['tick'],*[round(v*1e6)for v in [r['dist'],r['cr'],r['wh'],*r['hips']]],*[round(v*1e6)for k in ('wheel_F','wheel_R','cranks')for v in r['pose'][k]]]
 for s in ('L','R'):vals.extend(round(v*1e6)for v in r['pedals'][s]['ankle']+r['hands'][s]['wrist']+r['pedals'][s]['joint']+r['hands'][s]['joint'])
 return hashlib.sha256(json.dumps(vals,separators=(',',':')).encode()).hexdigest()
def validate_frame(row,f):
 if row.get('frame')!=f or not isinstance(row.get('steps'),list) or [r['tick']for r in row['steps']]!=([0]if f==0 else [2*f-1,2*f]) or row['pose']!=digest(row['steps'][-1]):raise ValueError('Missing actual cyclist frame/tick evidence')
 for r in row['steps']:verify_pose(r)
 if f:verify_step(*row['steps'])
 return row
def render_row(q,f,res,meta):
 verify_meta(meta)
 if res.get('forestManifestSHA')!=FOREST_SHA or verify_landscape(res.get('landscape',{}))!=verify_landscape(meta['landscape']) or res.get('seed')!=q['layout'] or res.get('actor') is not None or res.get('rider_source')!=meta['rider_source'] or res.get('sourceShas')!=meta['sourceShas'] or res.get('world')!=meta['world'] or res.get('triangles',0)<100000 or res.get('frame')!=f:raise ValueError('Wrong actual standalone cyclist world or actor')
 rows=res['stepEvidence']
 if not rows or digest(res)!=digest(rows[-1]):raise ValueError('Actual cycling transform mismatch')
 return validate_frame({'frame':f,'steps':rows,'pose':digest(rows[-1])},f)
