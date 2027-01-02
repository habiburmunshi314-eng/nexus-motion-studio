"""Independent fixed-tick source horse hoof and exact cart wheel contact guard."""
import hashlib,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS=json.loads((HERE/'carriage_pins.json').read_text());FOREST_SHA='9efe74b541dc68232b029e750013d83c7160960683712d536103670c41c89525'
DERIVED={f:hashlib.sha256((HERE/f).read_bytes()).hexdigest()for f in ['carriage_gait.json','carriage_hoof_samples.json','carriage_removed_stand.json','carriage_harness.json','carriage_wood_faces.json']}
PHASE={'rearL':0,'frontL':.25,'rearR':.5,'frontR':.75};SPEED=.62;RADIUS=.62;CYCLE=1.4;DUTY=.66
GATE=json.loads((HERE/'carriage_gait.json').read_text())['rows']
def near(a,b,tol=1e-6):return type(a)in(int,float)and math.isfinite(a)and abs(a-b)<=tol
def norm(a):return math.sqrt(sum(x*x for x in a))
def qerror(a,b):return 2*math.acos(min(1,abs(sum(x*y for x,y in zip(a,b)))/(norm(a)*norm(b))))
def verify_audit(a):
 if a.get('removed')!=648 or a.get('woodTriangles')!=3376 or a.get('preservedTriangles')!=4104 or len(a.get('weatheredNodes',[]))!=8:raise ValueError('Exact retained cart geometry or wood material ledger mismatch')
 return tuple(a['weatheredNodes'])+(a['removed'],a['woodTriangles'],a['preservedTriangles'])
def verify_hitch(proof):
 if not isinstance(proof,list)or len(proof)!=2:raise ValueError('Missing actual source tug section proof')
 for i,r in enumerate(proof):
  sign=-1 if i==0 else 1;expected=[sign*.432,.8505,-.06]
  if len(r.get('center',[]))!=3 or not all(near(a,b)for a,b in zip(r['center'],expected))or type(r.get('points'))is not int or r['points']<20 or not near(r.get('inner'),.047)or not .042<r.get('radius',0)<.047 or not .0008<=r.get('clearance',0)<=.004 or not near(r['inner']-r['radius'],r['clearance']):raise ValueError('Actual shaft/tug source triangle clearance')
 return tuple((tuple(r['center']),r['points'],round(r['radius']*1e6),round(r['clearance']*1e6))for r in proof)
def verify_live_hitch(r):
 verify_hitch(r.get('hitchProof'));actual=r.get('tugActual')
 if not isinstance(actual,list)or len(actual)!=2 or any(len(a)!=3 or not all(near(x,y)for x,y in zip(a,r['hitchProof'][i]['center']))for i,a in enumerate(actual)):raise ValueError('Actual tug center detached in motion')
def verify_extension(rows):
 if not isinstance(rows,list)or len(rows)!=2:raise ValueError('Missing actual dirt road continuation proof')
 for r,which,direction in zip(rows,[24,-74],[1,-1]):
  final=r.get('final',[])
  if r.get('end')!=which or r.get('direction')!=direction or r.get('rows')!=141 or r.get('triangles')!=2240 or not near(r.get('joinY'),0) or len(final)!=3 or not near(final[0],direction*67,.01)or not near(final[2],which+direction*140,.01)or not 5<final[1]<100:raise ValueError('Curved dirt road terrain join or continuity mismatch')
 return tuple((r['end'],r['direction'],r['rows'],r['triangles'],tuple(round(v*1e6)for v in r['final']))for r in rows)
def verify_pose(r):
 n=r['tick'];t=n/60
 if type(n)is not int or not 0<=n<=300 or not near(r['t'],t)or r['removedTriangles']!=648:raise ValueError('Horse cart fixed clock')
 verify_audit(r['cartAudit']);
 if 'hitchProof'in r:verify_live_hitch(r)
 if 'extensionProof'in r:verify_extension(r['extensionProof'])
 g=GATE[n%84]
 for k,phase in PHASE.items():
  f=r['feet'][k];e=g['legs'][k];p=(n%84)/84+phase;p%=1
  if not near(f['phase'],p)or type(f['stance'])is not bool or f['stance']!=(p<DUTY):raise ValueError('Four-beat horse stance timing')
  expected=[e['actual'][0],e['actual'][1],e['actual'][2]+t*SPEED-8]
  if not all(near(a,b,2e-6)for a,b in zip([f['lowX'],f['minY'],f['lowZ']],expected)):raise ValueError('Actual source weighted hoof position changed')
  if f['minY']<-.001 or f['minY']>.18 or (f['stance']and not .002<=f['minY']<=.007):raise ValueError('Horse actual planted hoof/ground contact')
 if len(r['wheelGap'])!=2 or max(abs(x)for x in r['wheelGap'])>.004:raise ValueError('Cart actual wheel tread contact')
 a=t*SPEED/RADIUS;expected=[math.sin(a/2),0,0,math.cos(a/2)];err=max(qerror(q,expected)for q in r['wheelAngles'])
 if err>1e-6:raise ValueError('Cart actual wheel pivot/distance')
 if r['shaftTip']!=[.43,.86,.144]or r['shaftTug']!=[.432,.8505,-.06]:raise ValueError('Source shaft/harness location drift')
 return err
def verify_step(a,b):
 if b['tick']!=a['tick']+1 or not near(b['t']-a['t'],1/60):raise ValueError('Cart clock discontinuity')
 for k in PHASE:
  fa,fb=a['feet'][k],b['feet'][k]
  if fa['stance']and fb['stance']and (abs(fa['lowZ']-fb['lowZ'])>2e-5 or abs(fa['lowX']-fb['lowX'])>2e-5):raise ValueError('Horse planted drift')
def verify_landscape(land):
 if land.get('historicDistantTrees',0)<80 or land.get('historicDistantFerns',0)<48 or land.get('tevyTrees',0)<200 or len(land.get('tevyLODs',[]))!=3 or not all(land['tevyLODs'])or land.get('tevyFerns',0)<25 or land.get('grass',0)<8000 or not near(land.get('tevyAnchorError'),.025,.001)or set(land.get('tevySpecies',[]))!={'european-beech','scots-pine','silver-birch'}:raise ValueError('Missing verified realistic woodland scene')
 return tuple(land['tevyLODs'])+(land['tevyTrees'],land['tevyFerns'],land['grass'],land['historicDistantTrees'],land['historicDistantFerns'])
def verify_meta(meta):
 if meta.get('cameraVersion')!='full-fit-swept-source-bounds-v2' or meta.get('forestManifestSHA')!=FOREST_SHA or meta.get('derivedPins')!=DERIVED or meta.get('sourceShas')!={n:r['sha256']for n,r in PINS.items()}or meta.get('sourceTriangles')!={n:r['triangles']for n,r in PINS.items()}or meta.get('horse_source')!='grab3d-arabian-horse-rigged'or meta.get('actor')is not None or type(meta.get('seed'))is not int or not isinstance(meta.get('world'),str):raise ValueError('Missing exact standalone generic cart/horse source world')
 return tuple((n,r['sha256'])for n,r in sorted(PINS.items()))+(meta['seed'],meta['world'],verify_audit(meta['cartAudit']),verify_hitch(meta.get('hitchProof')),verify_extension(meta.get('extensionProof')),verify_landscape(meta['landscape']))
def digest(r):
 verify_pose(r);vals=[r['tick'],round(r['t']*1e6)]
 for k in PHASE:vals.extend(round(r['feet'][k][f]*1e6)for f in ('minY','lowZ','lowX'))
 for q in r['wheelAngles']:vals.extend(round(x*1e6)for x in q)
 return hashlib.sha256(json.dumps(vals,separators=(',',':')).encode()).hexdigest()
def validate_frame(row,f):
 if row.get('frame')!=f or not isinstance(row.get('steps'),list)or [r['tick']for r in row['steps']]!=([0]if f==0 else [2*f-1,2*f])or row['pose']!=digest(row['steps'][-1]):raise ValueError('Missing actual horse cart frame/tick evidence')
 for r in row['steps']:verify_pose(r)
 if f:verify_step(*row['steps'])
 fit=row.get('fit',{});ndc=fit.get('ndc',[]);occ=fit.get('occluderStats',{})
 if len(ndc)!=2 or max(ndc)>.861 or min(ndc)<.05 or fit.get('blocked')!=0 or not isinstance(fit.get('treeClearance'),(int,float))or fit['treeClearance']<1.2 or occ.get('meshes',0)<15 or occ.get('instances',0)<500 or occ.get('relevant',0)<30 or not near(occ.get('windExpansionM'),.35):raise ValueError('Actual horse cart camera crop/occlusion or missing swept source mesh proof')
 for r in row['steps']:verify_live_hitch(r);verify_extension(r.get('extensionProof'))
 return row
def render_row(q,f,res,meta):
 verify_meta(meta)
 if res.get('forestManifestSHA')!=FOREST_SHA or verify_landscape(res.get('landscape',{}))!=verify_landscape(meta['landscape'])or res.get('seed')!=q['layout']or res.get('actor')is not None or res.get('horse_source')!=meta['horse_source']or res.get('sourceShas')!=meta['sourceShas']or res.get('derivedPins')!=DERIVED or res.get('world')!=meta['world']or res.get('triangles',0)<100000 or res.get('frame')!=f:raise ValueError('Wrong actual standalone horse cart world')
 rows=res['stepEvidence']
 if not rows or digest(res)!=digest(rows[-1]) or verify_hitch(res.get('hitchProof'))!=verify_hitch(meta.get('hitchProof')) or verify_extension(res.get('extensionProof'))!=verify_extension(meta.get('extensionProof')):raise ValueError('Actual horse cart transform mismatch')
 return validate_frame({'frame':f,'steps':rows,'pose':digest(rows[-1]),'fit':{k:res['fit'][k]for k in ('ndc','blocked','treeClearance','occluderStats','azimuthAdjustment')}},f)
