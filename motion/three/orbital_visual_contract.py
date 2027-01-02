"""Fictional illustrative animation checks only. Arbitrary scale/time; no operational mission models."""
import hashlib,math,json
SHA='be6f1968079d7a5ab3f1be4cee9e507c63663d6b994fd31c23d44e6d71dffc04'
NAMES={'dish','solar_wing_L','solar_wing_R','wing_L_panel_2','wing_R_panel_2','wing_L_panel_3','wing_R_panel_3','steerable_antenna'}
def need(v):
 if not v:raise ValueError('Invalid fictional satellite visual evidence')
def near(a,b,t=1e-7):return type(a) in (float,int) and math.isfinite(a) and abs(a-b)<=t
def qeuler(x,y,z):
 c1,c2,c3=math.cos(x/2),math.cos(y/2),math.cos(z/2);s1,s2,s3=math.sin(x/2),math.sin(y/2),math.sin(z/2)
 return [s1*c2*c3+c1*s2*s3,c1*s2*c3-s1*c2*s3,c1*c2*s3-s1*s2*c3,c1*c2*c3+s1*s2*s3]
def verify_pose(r):
 k=r['tick'];need(type(k)is int and 0<=k<=300);t=k/60;a=.42+.135*t;v=[93*math.sin(a),0,93*math.cos(a)];angles=[.18+.03*math.sin(t*.7),1.08+t*.20,.14+t*.06];q=qeuler(*angles)
 need(near(r['t'],t) and near(r['angle'],a) and near(r['radius'],93) and len(r['body'])==3 and all(near(x,y)for x,y in zip(r['body'],v)) and len(r['euler'])==3 and all(near(x,y)for x,y in zip(r['euler'],angles)) and len(r['spin'])==4 and all(near(x,y)for x,y in zip(r['spin'],q)))
 need(near(r['planet'],.25+t*.065) and near(r['cloud'],t*.013) and set(r['pivots'])==NAMES and all(r['pivots'][n]==[0,0,0,1]for n in NAMES))
 bb=r['bounds'];need(len(bb)==2 and all(len(v)==3 for v in bb) and all(bb[0][j]<bb[1][j] for j in range(3)) and all(bb[0][j]<=v[j]<=bb[1][j]for j in range(3)));corner=min(math.sqrt(sum(bb[1 if i&(1<<j)else 0][j]**2 for j in range(3)))for i in range(8))-82.2;bound=math.sqrt(sum((0 if bb[0][j]<=0<=bb[1][j] else min(abs(bb[0][j]),abs(bb[1][j])))**2 for j in range(3)))-82.2;need(near(r['atmosphereClearance'],corner) and bound>5)
def verify_step(a,b):need(b['tick']==a['tick']+1 and near(b['angle']-a['angle'],.135/60) and near(b['planet']-a['planet'],.065/60) and near(b['cloud']-a['cloud'],.013/60))
def digest(r):
 verify_pose(r);vals=[r['tick'],*[round(v*1e6)for v in [*r['body'],*r['spin'],r['planet'],r['cloud'],*r['bounds'][0],*r['bounds'][1]]]];return hashlib.sha256(json.dumps(vals,separators=(',',':')).encode()).hexdigest()
def verify_meta(meta):
 need(meta.get('sha')==SHA and meta.get('sourceTriangles')==6472 and meta.get('actor')is None and type(meta.get('seed'))is int and isinstance(meta.get('world'),str) and meta.get('illustration')is True);return (SHA,meta['seed'],meta['world'])
def validate_frame(row,f):
 need(row.get('frame')==f and isinstance(row.get('steps'),list) and [r['tick'] for r in row['steps']]==([0]if not f else [2*f-1,2*f]) and len(row.get('ndc',[]))==2 and all(near(v,0,.9)for v in row['ndc']))
 for r in row['steps']:verify_pose(r)
 need(row['pose']==digest(row['steps'][-1]))
 if f:verify_step(*row['steps'])
 return row
def render_row(q,f,res,meta):
 verify_meta(meta);need(res.get('seed')==q['layout'] and res.get('sha')==SHA and res.get('actor')is None and res.get('world')==meta['world'] and res.get('triangles',0)>40000 and res.get('frame')==f);rows=res['stepEvidence'];need(bool(rows) and digest(res)==digest(rows[-1]));return validate_frame({'frame':f,'steps':rows,'pose':digest(rows[-1]),'ndc':res['ndc']},f)
