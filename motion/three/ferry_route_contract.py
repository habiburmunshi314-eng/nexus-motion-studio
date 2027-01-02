"""Narrow illustrative ferry fixed tick and boundary verification."""
import math,hashlib,json
SHA='c6afaae8bb66da747e3059d5dc17df56a221a94e6a13c8e9a199ddeb9154e0d5'
SIZE=[20.10122141830943,28.234679509981703,92.10218331383572]
def near(a,b,tol=1e-7):return type(a) in (int,float) and math.isfinite(a) and abs(a-b)<=tol
def angle_q(a,ix):r=[0.,0.,0.,math.cos(a/2)];r[ix]=math.sin(a/2);return r
def err(a,b):return 2*math.acos(min(1,abs(sum(i*j for i,j in zip(a,b)))/math.sqrt(sum(i*i for i in a)*sum(j*j for j in b))))
def verify_pose(r):
 k=r['tick'];t=k/60
 if type(k) is not int or not 0<=k<=300 or not near(r['time'],t) or not near(r['z'],-11+4.4*t) or len(r['support'])!=4 or not near(r['target'],sum(r['support'])/4) or abs(r['heave']-r['target'])>.4:raise ValueError('Invalid ferry timeline/wave support')
 for name,rate,ax in [('propeller_L',math.pi*4.4,2),('propeller_R',-math.pi*4.4,2),('radar_scanner',math.pi*.8,1)]:
  if not near(r['angles'][name],rate*t) or err(r['pivotQs'][name],angle_q(rate*t,ax))>1e-6:raise ValueError('Ferry propeller or radar mismatch')
 for name in ('rudder_L','rudder_R','bow_visor','bow_ramp','stern_ramp'):
  if err(r['pivotQs'][name],[0,0,0,1])>1e-6:raise ValueError('Ferry ramp/visor or rudder not in authored rest')
 n=r['normal'];q=[n[2],0,-n[0],1+n[1]]
 if len(n)!=3 or not near(math.sqrt(sum(v*v for v in n)),1) or n[1]<.98 or err(q,r['pose'])>1e-6:raise ValueError('Ferry body normal mismatch')
def verify_step(a,b):
 if b['tick']!=a['tick']+1 or not near(b['z']-a['z'],4.4/60):raise ValueError('Missing ferry fixed tick')
 vy=a['vy'];h=a['heave'];v=vy+(12*(b['target']-h)-6*vy)/60
 n=a['normal'];nx=n[0]/n[1];nz=n[2]/n[1];s=b['support'];sx=((s[1]+s[3])-(s[0]+s[2]))/20;sz=((s[2]+s[3])-(s[0]+s[1]))/108
 nx+=(-sx-nx)*.08;nz+=(-sz-nz)*.08
 if not near(b['vy'],v) or not near(b['heave'],h+v/60) or not near(b['normal'][0]/b['normal'][1],nx) or not near(b['normal'][2]/b['normal'][1],nz):raise ValueError('Ferry damped pose continuity mismatch')
def digest(r):
 verify_pose(r)
 vals=[r['tick'],*[round(v*1e6) for v in [r['z'],r['heave'],r['vy'],*r['pose']]],*[round(v*1e6) for k in sorted(r['pivotQs']) for v in r['pivotQs'][k]]]
 return hashlib.sha256(json.dumps(vals,separators=(',',':')).encode()).hexdigest()
def verify_meta(meta):
 if meta.get('sha')!=SHA or meta.get('sourceTriangles')!=52069 or len(meta.get('size',[]))!=3 or any(not near(a,b,1e-4) for a,b in zip(meta['size'],SIZE)) or meta.get('wave_count')!=12 or meta.get('significantHeight')!=.7 or meta.get('actor') is not None or type(meta.get('seed')) is not int or not isinstance(meta.get('world'),str):raise ValueError('Invalid exact ferry source metadata')
 return (SHA,meta['seed'],meta['world'])
def validate_frame(row,f):
 if row.get('frame')!=f or not isinstance(row.get('steps'),list) or [r['tick'] for r in row['steps']]!=([0] if not f else [2*f-1,2*f]) or len(row.get('waveErrors',[]))!=4 or not all(near(v,0,.12) for v in row['waveErrors']):raise ValueError('Missing actual ferry tick/wave evidence')
 for r in row['steps']:verify_pose(r)
 if row['pose']!=digest(row['steps'][-1]):raise ValueError('Ferry pose digest mismatch')
 if f:verify_step(*row['steps'])
 return row
def render_row(q,f,res,meta):
 verify_meta(meta)
 if res.get('seed')!=q['layout'] or res.get('sha')!=SHA or res.get('actor') is not None or res.get('world')!=meta['world'] or res.get('triangles',0)<100000 or res.get('frame')!=f:raise ValueError('Wrong rendered ferry world')
 rows=res['stepEvidence']
 if not rows or digest(res)!=digest(rows[-1]):raise ValueError('Ferry actual frame/tick mismatch')
 return validate_frame({'frame':f,'steps':rows,'pose':digest(rows[-1]),'waveErrors':res['errors']},f)
