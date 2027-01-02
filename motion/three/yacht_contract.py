"""Independent illustrative yacht fixed-tick, authored source and frame boundary checks."""
import math,hashlib,json
SHA='67f96c2fafba81596b38d88f5d93fe7667ea6c0a2170f058b2b42df05f83705f'
SIZE=[4.2008302156971835,22.130000591278076,14.666121144048368]
SUP=[(-1.35,-4),(1.35,-4),(-1.35,4),(1.35,4),(0,0)]
NAMES={'boom','mainsail_set','mainsail_furled','genoa_set','genoa_furled','propeller','rudder','swim_platform','wheel_L','wheel_R'}
DT=1/60
def need(ok):
 if not ok:raise ValueError('Invalid yacht source/frame dynamics evidence')
def near(a,b,t=2e-7):return type(a) in (int,float) and math.isfinite(a) and abs(a-b)<=t
def verify_pose(r):
 k=r['tick'];t=k*DT;need(type(k)is int and 0<=k<=300 and near(r['time'],t))
 wind=7+.45*math.sin(t*1.23+.5);need(near(r['wind'],wind) and near(r['drive'],.5*1.225*wind**2*49*.56) and near(r['acc'],(r['drive']-r['drag'])/9200) and 2<=r['v']<=2.3)
 h=r['support'];need(len(h)==5 and all(near(x,0,.5)for x in h));target=sum(h)/5;sx=(h[1]+h[3]-h[0]-h[2])/5.4;sz=(h[2]+h[3]-h[0]-h[1])/16;heel=min(.19,.5*1.225*wind**2*76*.74*6.2/(9200*9.81*.95));tr=heel+math.atan(sx);tp=-math.atan(sz);need(near(r['target'],target) and near(r['targetRoll'],tr) and near(r['targetPitch'],tp))
 a=r['pitch'];b=r['roll'];q=(math.sin(a/2)*math.cos(b/2),-math.sin(a/2)*math.sin(b/2),math.cos(a/2)*math.sin(b/2),math.cos(a/2)*math.cos(b/2));need(abs(a)<.12 and abs(b)<.3 and len(r['pose'])==4 and all(near(x,y)for x,y in zip(r['pose'],q)))
 need(len(r['probes'])==5)
 for (x,z),p in zip(SUP,r['probes']):
  expected=(x*math.cos(b),r['heave']+x*math.sin(b)*math.cos(a)-z*math.sin(a),r['z']+x*math.sin(b)*math.sin(a)+z*math.cos(a));need(len(p['body'])==3 and all(near(v,w,1e-6)for v,w in zip(expected,p['body'])) and near(p['body'][1]-p['wave'],p['waterlineError']) and abs(p['waterlineError'])<.5)
 need(set(r['sourceVisible'])==NAMES and all(r['sourceVisible'][n] is (n not in ('mainsail_furled','genoa_furled')) for n in NAMES))
 need(set(r['pivotQs'])==NAMES and all(len(r['pivotQs'][n])==4 and all(near(v,w)for v,w in zip(r['pivotQs'][n],(0,0,0,1)))for n in NAMES))
 if k==0:
  need(near(r['z'],-9) and near(r['v'],2.05) and near(r['drag'],138*2.05**2))
  for q,d,vq in [('heave',target,'vy'),('roll',tr,'wr'),('pitch',tp,'wp')]:need(near(r[q],d) and near(r[vq],0))
def verify_step(a,b):
 need(b['tick']==a['tick']+1 and near(b['drag'],138*a['v']**2) and near(b['v'],a['v']+b['acc']*DT) and near(b['z'],a['z']+b['v']*DT))
 for q,d,vq,K,D in [('heave',b['target'],'vy',10.5,5.1),('roll',b['targetRoll'],'wr',7.8,4.4),('pitch',b['targetPitch'],'wp',8.4,4.5)]:
  vel=a[vq]+(K*(d-a[q])-D*a[vq])*DT;need(near(b[vq],vel) and near(b[q],a[q]+vel*DT))
def digest(r):
 verify_pose(r);vals=[r['tick'],*[round(v*1e6) for v in [r['z'],r['v'],r['heave'],r['vy'],r['roll'],r['wr'],r['pitch'],r['wp'],*r['pose']]]];return hashlib.sha256(json.dumps(vals,separators=(',',':')).encode()).hexdigest()
def verify_meta(meta):
 need(meta.get('sha')==SHA and meta.get('sourceTriangles')==26771 and len(meta.get('size',[]))==3 and all(near(a,b,1e-4)for a,b in zip(meta['size'],SIZE)) and meta.get('wave_count')==12 and meta.get('significantHeight')==.38 and meta.get('actor')is None and type(meta.get('seed'))is int and isinstance(meta.get('world'),str));return (SHA,meta['seed'],meta['world'])
def validate_frame(row,f):
 need(row.get('frame')==f and isinstance(row.get('steps'),list) and [r['tick']for r in row['steps']]==([0]if not f else [2*f-1,2*f]) and len(row.get('waveErrors',[]))==5 and all(near(v,0,.01)for v in row['waveErrors']) and len(row.get('ndc',[]))==2 and all(near(v,0,.98)for v in row['ndc']))
 for r in row['steps']:verify_pose(r)
 need(row['pose']==digest(row['steps'][-1]))
 if f:verify_step(*row['steps'])
 return row
def render_row(q,f,res,meta):
 verify_meta(meta);need(res.get('seed')==q['layout'] and res.get('sha')==SHA and res.get('actor')is None and res.get('world')==meta['world'] and res.get('triangles',0)>100000 and res.get('frame')==f);rows=res['stepEvidence'];need(bool(rows) and digest(res)==digest(rows[-1]));return validate_frame({'frame':f,'steps':rows,'pose':digest(rows[-1]),'waveErrors':res['errors'],'ndc':res['ndc']},f)
