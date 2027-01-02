"""Independent exact source articulation, wheel tread and ram fixed-tick gate."""
import hashlib,json,math
from pathlib import Path
DT=1/60;V=2.8;A=1.75;B=3.45;TRACK=1.08;R=.83
PIN=json.loads(Path(__file__).with_name('articulated_truck_pins.json').read_text());FOREST_SHA=PIN['forestManifest']['sha256']
KEYS=('FL','FR','ML','MR','RL','RR')
def ang(t):
 if t<1.65:u=max(0,t)/1.65;return .19*u*u*(3-2*u),.19*6*u*(1-u)/1.65
 if t<=3.35:return .19,0
 if t<5:u=(t-3.35)/1.65;return .19*(1-u*u*(3-2*u)),-.19*6*u*(1-u)/1.65
 return 0,0
def vel(t):
 g,gd=ang(t);w=(V*math.sin(g)-A*gd)/(B*math.cos(g)+A);wf=w+gd;fv=V*math.cos(g)+B*w*math.sin(g)
 d={}
 for side,x in [('L',TRACK),('R',-TRACK)]:
  d['F'+side]=fv-wf*x;d['M'+side]=d['R'+side]=V-w*x
 return g,gd,w,wf,fv,d
def near(a,b,t=1e-6):return type(a) in(int,float)and math.isfinite(a)and abs(a-b)<=t
def err(a,b):return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))
def qerr(q,p):return 2*math.acos(min(1,abs(sum(a*b for a,b in zip(q,p)))/math.sqrt(sum(a*a for a in q)*sum(b*b for b in p))))
def rot(theta,x,z):return [math.cos(theta)*x+math.sin(theta)*z,-math.sin(theta)*x+math.cos(theta)*z]
def add(a,b):return [a[0]+b[0],a[1]+b[1]]
def pos(center,y,xz):v=add(center,xz);return [v[0],y,v[1]]
def qx(a):return [math.sin(a/2),0,0,math.cos(a/2)]
def qyx(y,a):return [math.cos(y/2)*math.sin(a/2),math.sin(y/2)*math.cos(a/2),-math.sin(y/2)*math.sin(a/2),math.cos(y/2)*math.cos(a/2)]
def expected():
 theta=0;x=-.9;z=-14;dist={k:0 for k in KEYS};out=[]
 for n in range(301):
  t=n*DT
  if n:
   _,_,w,_,_,sp=vel(t-DT/2);half=theta+w*DT/2;x+=V*math.sin(half)*DT;z+=V*math.cos(half)*DT;theta+=w*DT
   for k in dist:dist[k]+=sp[k]*DT
  g,gd,w,wf,fv,sp=vel(t);C=[x,z];root=add(C,rot(theta,0,1.9));H=add(C,rot(theta,0,B));F=add(H,rot(theta+g,0,A))
  out.append((t,theta,g,gd,w,wf,C,root,H,F,dict(dist),sp))
 return out
EXPECTED=expected()
def verify_geometry(r):
 if set(r.get('wheelRadii',{}))!=set(KEYS)or any(len(v)!=4 or not all(near(a,b,2e-6)for a,b in zip(v,[-.83,.83,-.83,.83]))for v in r['wheelRadii'].values()):raise ValueError('Wrong source wheel radius geometry')
 if set(r.get('ramBounds',{}))!={'L','R'}:raise ValueError('Wrong source ram geometry')
 for b in r['ramBounds'].values():
  if not near(b['barrelForward'],.631180644,2e-6)or not near(b['rodBack'],.724540353,2e-6):raise ValueError('Wrong exact source telescopic geometry')
 ranges=r.get('extensionProof',[])
 if len(ranges)!=2 or any(not near(x.get('joinY'),0)or x.get('rows')!=141 or x.get('triangles')!=2240 for x in ranges):raise ValueError('Missing curved graded dirt continuation')
 return (tuple(tuple(r['wheelRadii'][k])for k in KEYS),tuple((s,r['ramBounds'][s]['barrelForward'],r['ramBounds'][s]['rodBack'])for s in ('L','R')))
def verify_pose(r):
 n=r['tick']
 if type(n)is not int or not 0<=n<=300:raise ValueError('Bad articulated fixed tick')
 t,theta,g,gd,w,wf,C,root,H,F,dist,sp=EXPECTED[n];verify_geometry(r)
 if not near(r['t'],t)or not near(r['theta'],theta)or not near(r['gamma'],g)or err(r['root'],[root[0],.03,root[1]])>1e-6 or err(r['hinge'],[H[0],1.08,H[1]])>2e-6 or qerr(r['frontQ'],[0,math.sin(g/2),0,math.cos(g/2)])>1e-6:raise ValueError('Actual articulation/hinge path')
 if set(r['wheelsActual'])!=set(KEYS):raise ValueError('Missing source six wheels')
 for k,a in r['wheelsActual'].items():
  side=TRACK if k.endswith('L')else -TRACK
  hub=pos(F,.83,rot(theta+g,side,0))if k.startswith('F')else pos(C,.83,rot(theta,side,.85 if k.startswith('M')else -.85))
  if err(a['hub'],hub)>2e-6 or not near(r['wheelDist'][k],dist[k])or not near(r['wheelSpeeds'][k],sp[k])or max(qerr(a['localQ'],qx(dist[k]/R)),qerr(a['worldQ'],qyx(theta+g if k.startswith('F')else theta,dist[k]/R)))>1e-6:raise ValueError('Actual six-wheel distance/pivot relation')
  if not near(a['ground'],0,1e-6)or not near(a['gap'],a['tread'][1]-a['ground'],1e-6)or abs(a['gap'])>.001 or abs(a['tread'][0])>4.4 or not -74<=a['tread'][2]<=24:raise ValueError('Physical tire/road contact')
 if set(r['rams'])!={'L','R'}:raise ValueError('Articulated hauler missing ram anchors')
 for s,a in r['rams'].items():
  sign=1 if s=='L'else -1;base=pos(root,1.11,rot(theta,sign*.55,1.05));tip=pos(H,1.11,rot(theta+g,sign*.48,.55));length=err(base,tip)
  if err(a['base'],base)>2e-6 or err(a['tip'],tip)>2e-6 or not near(a['len'],length,2e-6)or a['axisError']>1e-6 or not .15<a['overlap']<.5 or not near(a['overlap'],r['ramBounds'][s]['barrelForward']+r['ramBounds'][s]['rodBack']-length,2e-6):raise ValueError('Actual source steering ram detached')
 return True
def verify_step(a,b):
 if b['tick']!=a['tick']+1 or not near(b['t']-a['t'],DT):raise ValueError('Articulated truck clock discontinuity')
 for k in KEYS:
  p=a['wheelsActual'][k]['hub'];q=b['wheelsActual'][k]['hub'];dx=q[0]-p[0];dz=q[2]-p[2];y=(a['theta']+b['theta'])/2
  if k.startswith('F'):y+=(a['gamma']+b['gamma'])/2
  along=dx*math.sin(y)+dz*math.cos(y);side=dx*math.cos(y)-dz*math.sin(y)
  if abs(along-(b['wheelDist'][k]-a['wheelDist'][k]))>.0005 or abs(side)>(.0005 if k.startswith('F')else .2*DT):raise ValueError('Actual longitudinal tire travel/front lateral/tandem scrub')
def verify_landscape(land):
 if land.get('tevyTrees',0)<250 or land.get('historicDistantTrees',0)<80 or land.get('historicDistantFerns',0)<48 or len(land.get('tevyLODs',[]))!=3 or not all(land['tevyLODs'])or land.get('grass',0)<8000 or not near(land.get('tevyAnchorError'),.025,.001):raise ValueError('Missing real grounded truck road landscape')
 return tuple(land['tevyLODs'])+(land['tevyTrees'],land['tevyFerns'],land['grass'],land['historicDistantTrees'],land['historicDistantFerns'])
def verify_meta(m):
 if m.get('sourceShas')!={'dump-truck':PIN['dump-truck']['sha256']}or m.get('sourceTriangles')!={'dump-truck':47410}or m.get('forestManifestSHA')!=FOREST_SHA or m.get('actor')is not None or not isinstance(m.get('world'),str)or type(m.get('seed'))is not int:raise ValueError('Wrong exact generic articulated civilian source')
 return (m['world'],m['seed'],verify_geometry(m),verify_landscape(m['landscape']))
def digest(r):
 verify_pose(r);a=[r['tick'],*[round(v*1e6)for v in [*r['root'],r['theta'],r['gamma'],*r['hinge']]]]
 for k in KEYS:a.extend(round(v*1e6)for v in [r['wheelDist'][k],*r['wheelsActual'][k]['hub'],*r['wheelsActual'][k]['worldQ']])
 for s in ('L','R'):a.extend(round(v*1e6)for v in [r['rams'][s]['len'],*r['rams'][s]['base'],*r['rams'][s]['tip']])
 return hashlib.sha256(json.dumps(a,separators=(',',':')).encode()).hexdigest()
def validate_frame(row,f):
 if row.get('frame')!=f or not isinstance(row.get('steps'),list)or [r['tick']for r in row['steps']]!=([0]if f==0 else [2*f-1,2*f])or row['pose']!=digest(row['steps'][-1]):raise ValueError('Missing actual articulated truck tick evidence')
 for r in row['steps']:verify_pose(r)
 if f:verify_step(*row['steps'])
 fit=row.get('fit',{});ndc=fit.get('ndc',[])
 if len(ndc)!=2 or max(ndc)>.861 or min(ndc)<.05 or fit.get('occluders')!=0 or fit.get('boxes',0)<20:raise ValueError('Actual source truck fit/occlusion')
 return row
def render_row(q,f,res,meta):
 verify_meta(meta)
 if res.get('sourceShas')!=meta['sourceShas']or res.get('forestManifestSHA')!=FOREST_SHA or res.get('actor')is not None or res.get('seed')!=q['layout']or res.get('world')!=meta['world']or res.get('frame')!=f or res.get('triangles',0)<100000 or verify_landscape(res['landscape'])!=verify_landscape(meta['landscape']):raise ValueError('Wrong actual articulated truck world')
 steps=res['stepEvidence']
 if not steps or digest(res)!=digest(steps[-1]):raise ValueError('Actual articulated transform mismatch')
 return validate_frame({'frame':f,'steps':steps,'pose':digest(steps[-1]),'fit':{k:res['fit'][k]for k in ['ndc','occluders','boxes','delta']}},f)
