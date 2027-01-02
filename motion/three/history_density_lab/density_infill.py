"""Dormant constrained historic street infill; original code, no renderer."""
from pathlib import Path
from collections import defaultdict
import argparse,copy,hashlib,json,math,random,sys
import numpy as np
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
from shapely.prepared import prep
ROOT=Path(__file__).resolve().parent
def bind_labs(pr=None,fr=None):
 pr=Path(pr or ROOT.parent/'history_data_lab').resolve();fr=Path(fr or ROOT.parent/'history_facade_data_lab').resolve()
 pins=[(pr,'source_manifest.json','af4d394bf5927ad4fe1bb7b5130fc96c141ad7cbc60a63a3ea1d0bf81d167d20'),
       (pr,'plan_history.py','742e6e67824233597380eb740fb92dbde1b5f77bce889bf8dc64e67771afd239'),
       (pr,'source_guard.py','97fe27913dd18e7f43906e99887994737e9ee6545782df9373a0c60d838ec148'),
       (fr,'pinned_sources.json','635b698f3708dc933cb1439907d23c02fe9660ccaa5940ff962886d1d7b74a69'),
       (fr,'facade_data.py','a0689655ea7130d1afa9e4f87dbd1a1ff5d823efff40a2979f1fcf33cf124461')]
 for p,n,h in pins:
  q=p/n
  if not q.is_file() or q.is_symlink() or hashlib.sha256(q.read_bytes()).hexdigest()!=h:raise ValueError('Changed pinned sibling source '+n)
 for name,p in (('plan_history',pr/'plan_history.py'),('source_guard',pr/'source_guard.py'),('facade_data',fr/'facade_data.py')):
  if name in sys.modules and Path(getattr(sys.modules[name],'__file__','')).resolve()!=p:raise ValueError('Import collision before execution')
 for p in (pr,fr):
  if str(p) not in sys.path:sys.path.insert(0,str(p))
 import plan_history as planner,facade_data as facade
 if Path(planner.__file__).resolve()!=pr/'plan_history.py' or Path(facade.__file__).resolve()!=fr/'facade_data.py':raise ValueError('Import collision')
 planner.verify_sources();facade.verify_source();return planner,facade
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def mul(a,b):return (a[0]*b,a[1]*b)
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def dist(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def unit(a):
 l=math.hypot(*a)
 if l<1e-8:raise ValueError('Degenerate segment')
 return tuple(x/l for x in a)
def union_length(intervals):
 length=0.;end=-1e99
 for lo,hi in sorted(intervals):
  if hi>end:length+=max(0.,hi-max(lo,end));end=hi
 return length
def source_city(plan,planner):
 rng=np.random.default_rng(plan['seed'])
 src=planner.load_organic()([0,0],38,{'city_block':17,'chaos':.48,'lanes':1600,'thickness':13},{'artery':5.2,'street':4.6,'lane':3.6},rng,height=lambda x,z:0,wall=False,n_gates=3,plaza=True)
 roads=[{'points':list(q['geom'].coords),'width':q['w'],'rank':q['rank']} for q in src['lines'] if q['kind']=='street' and q['w']>0]
 if json.dumps(roads)!=json.dumps(plan['roads']) or json.dumps(list(src['plaza'].exterior.coords))!=json.dumps(plan['plaza']):raise ValueError('Road/plaza differs from pinned seed')
 return src
def routes(plan):
 edges=[];nodes=defaultdict(list)
 for rid,r in enumerate(plan['roads']):
  pts=[tuple(x) for x in r['points']]
  for sid,(a,b) in enumerate(zip(pts,pts[1:])):
   L=dist(a,b)
   if L<2.3:continue
   key=lambda x:tuple(round(z,5) for z in x)
   e={'eid':len(edges),'rid':rid,'sid':sid,'a':a,'b':b,'length':L,'width':float(r['width']),'keys':[key(a),key(b)]}
   nodes[key(a)].append((e['eid'],False));nodes[key(b)].append((e['eid'],True));edges.append(e)
 def direct(e,rev):return {**e,'a':e['b'] if rev else e['a'],'b':e['a'] if rev else e['b'],'keys':list(reversed(e['keys'])) if rev else e['keys']}
 found={}
 def explore(path,total):
  if total>=25:
   ids=tuple(e['eid'] for e in path);key=min(ids,ids[::-1])
   if total<=40:found.setdefault(key,path)
   return
  if len(path)>=5:return
  prev=path[-1];u=unit(sub(prev['b'],prev['a']))
  for eid,rev in nodes[prev['keys'][1]]:
   if eid in {e['eid'] for e in path}:continue
   nxt=direct(edges[eid],rev);v=unit(sub(nxt['b'],nxt['a']))
   if dot(u,v)<math.cos(math.radians(85)) or total+nxt['length']>40:continue
   explore([*path,nxt],total+nxt['length'])
 for e in edges:
  explore([direct(e,False)],e['length']);explore([direct(e,True)],e['length'])
 return list(found.values())
def fronts(data):
 out=[]
 for b in data['buildings']:
  f=b['facades'][b['frontage_index']]
  out.append({'id':b['id'],'a':tuple(f['a']),'b':tuple(f['b']),'mid':tuple(f['mid']),'normal':tuple(f['normal'])})
 return out
def coverage(route,ff,details=False):
 length=sum(e['length'] for e in route);total=0.;spans=[[[],[]] for _ in route];qualified=set()
 for f in ff:
  elig=[]
  for i,e in enumerate(route):
   a,b=e['a'],e['b'];L=e['length'];t=unit(sub(b,a));n=(-t[1],t[0]);ft=unit(sub(f['b'],f['a']))
   if abs(dot(t,ft))<.78:continue
   lat=dot(sub(f['mid'],a),n);side=1 if lat>0 else -1
   if abs(lat)<e['width']/2-.05 or abs(lat)>e['width']/2+3 or dot(f['normal'],mul(n,-side))<.7:continue
   lo,hi=sorted(dot(sub(x,a),t) for x in (f['a'],f['b']));lo=max(0.,lo);hi=min(L,hi)
   if hi>lo+.05:elig.append((hi-lo,-abs(lat),-i,i,side,lo,hi))
  # Unique, conservative frontage: assign each physical facade to only one best edge.
  if elig:
   _,_,_,i,side,lo,hi=max(elig);spans[i][0 if side==1 else 1].append((lo,hi));qualified.add(f['id'])
 rows=[]
 for e,ss in zip(route,spans):
  m=sum(union_length(x) for x in ss);total+=m;rows.append({'length_m':e['length'],'coverage':m/(2*e['length'])})
 result={'route_length_m':length,'covered_frontage_m':total,'frontage_ratio':total/(2*length),'qualifying_buildings':len(qualified),'segments':rows}
 return result if details else result['frontage_ratio']
def candidate(seed,index,e,side,t,w,d):
 rng=random.Random((seed+17)*1000003+index*613+e['eid']*379+int(t*100)*11+int(w*100))
 u=unit(sub(e['b'],e['a']));left=(-u[1],u[0]);out=mul(left,-side)
 front=add(add(e['a'],mul(u,t)),mul(left,side*(e['width']/2+.70)));center=add(front,mul(out,-d/2))
 ring=[add(add(center,mul(u,i*w/2)),mul(out,j*d/2)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 stories=rng.choice([2,2,3] if min(w,d)<3.7 else [1,2,2,3]);fh=rng.uniform(2.60,2.88)
 p={'id':f"infill-{seed}-{e['eid']}-{side}-{index}",'cell':-1,'x':center[0],'z':center[1],'yaw':math.atan2(out[0],out[1]),'width':w,'depth':d,'stories':stories,'height':stories*fh,'floorHeight':fh,'trim':rng.uniform(.28,.36),'gable':w*.5*rng.uniform(.72,.96),'doorX':rng.uniform(-.20,.20),'wallColor':rng.choice([0xe6d6ba,0xdbcbae,0xdcd0ae,0xe9dcc4]),'roofColor':rng.choice([0xa17b63,0x96948a,0xaa9c82]),'weathering':rng.random(),'chimney':rng.random()>.25,'roofVariant':rng.randrange(3),'front':front,'outward':out,'footprint':ring}
 f={'id':p['id'],'a':add(front,mul(u,-w/2)),'b':add(front,mul(u,w/2)),'mid':front,'normal':out}
 return p,f
def options(plan,e,src,old_polys):
 cells=src['cells'];roads=unary_union([LineString(r['points']).buffer(r['width']/2) for r in plan['roads']])
 reserved=roads.union(Polygon(plan['plaza'])).buffer(.35)
 blocked=prep(unary_union([reserved,*[p.buffer(.43,join_style=2) for p in old_polys]]));city=prep(src['city'].buffer(-.10))
 out=[];seen=set();index=0;L=e['length']
 for side in (-1,1):
  for w in (5.8,5.1,4.5,3.9,3.4,3.1):
   for d in (5.8,4.85,4.05,3.65):
    start=w/2+.12;stop=L-w/2-.12
    for k in range(max(0,int(math.floor((stop-start)/.45))+1)):
     t=start+k*.45;p,f=candidate(plan['seed'],index,e,side,t,w,d);index+=1;poly=Polygon(p['footprint'])
     if not poly.is_valid or poly.area<10 or not city.contains(poly.buffer(.10)) or blocked.intersects(poly):continue
     ids=[i for i,c in enumerate(cells) if c.buffer(-.08).covers(poly)]
     if len(ids)!=1:continue
     p['cell']=ids[0];key=tuple(round(v,2) for v in (p['x'],p['z'],w,d,p['yaw']))
     if key in seen:continue
     seen.add(key);out.append((p,f,poly))
 return out
def optimize(plan,route,src,old_fronts,old_polys,cache):
 opts=[]
 for e in route:
  key=(e['eid'],e['a'])
  if key not in cache:cache[key]=options(plan,e,src,old_polys)
  opts.extend(cache[key])
 chosen=[];ff=list(old_fronts);polys=list(old_polys);ratio=coverage(route,ff)
 for _ in range(min(14,32-len(plan['plots']))):
  ranks=[]
  for p,f,g in opts:
   if any(g.distance(q)<.43 for q in polys):continue
   new=coverage(route,[*ff,f]);gain=new-ratio
   if gain>.008:ranks.append((gain+.00005*g.area,new,p,f,g))
  if not ranks:break
  _,new,p,f,g=max(ranks,key=lambda t:(t[0],t[1],-t[2]['x'],-t[2]['z'],t[2]['width']))
  chosen.append(p);ff.append(f);polys.append(g);ratio=new
  if .615<=ratio<=.84:break
 return chosen,ratio
def infill(plan,planner_root=None,facade_root=None):
 planner,facade=bind_labs(planner_root,facade_root)
 if plan.get('era')!='medieval_europe' or plan.get('version')!='historical-organic-v2':raise ValueError('Unsupported plan')
 prior=facade.compile_plan(plan,plan['seed']);old=fronts(prior);polys=[Polygon(q['footprint']) for q in plan['plots']]
 src=source_city(plan,planner);paths=routes(plan)
 if not paths:return {'seed':plan['seed'],'status':'HOLD_NO_CONNECTED_ROUTE','plan':copy.deepcopy(plan),'visual_hold':True}
 def score(r):
  L=sum(e['length'] for e in r);return (coverage(r,old)-.002*abs(L-28),-len(r),-L)
 paths.sort(key=score,reverse=True);attempts=[];best=0.;cache={}
 for route in paths[:120]:
  chosen,estimate=optimize(plan,route,src,old,polys,cache);best=max(best,estimate);before=coverage(route,old,True)
  attempts.append({'route_length_m':before['route_length_m'],'before':before['frontage_ratio'],'estimated_after':estimate,'new_buildings':len(chosen)})
  if estimate<.60:continue
  new=copy.deepcopy(plan)
  for i,p in enumerate(chosen):
   p=copy.deepcopy(p);p['id']=f"infill-{plan['seed']}-{i:02d}";new['plots'].append(p)
  new['plotsCount']=len(new['plots'])
  blocked=unary_union([LineString(r['points']).buffer(r['width']/2) for r in new['roads']]).union(Polygon(new['plaza']))
  new['minFootprintRoadClearance']=min(Polygon(q['footprint']).distance(blocked) for q in new['plots'])
  # All new footprints kept >=.35m from ALL roads/plaza; preexisting untouched.
  if any(Polygon(q['footprint']).distance(blocked)<.35-1e-6 for q in new['plots'][len(plan['plots']):]):raise ValueError('Infill road edge clearance')
  if new['plots'][:len(plan['plots'])]!=plan['plots'] or new['roads']!=plan['roads'] or new['plaza']!=plan['plaza']:raise ValueError('Original identity changed')
  try:actual=facade.compile_plan(new,plan['seed'])
  except ValueError as exc:attempts[-1]['reject']=str(exc);continue
  after=coverage(route,fronts(actual),True);attempts[-1]['actual_after']=after['frontage_ratio']
  if not .60<=after['frontage_ratio']<=.85 or after['qualifying_buildings']<5 or any(q['length_m']>=4 and q['coverage']<.48 for q in after['segments']):continue
  return {'seed':plan['seed'],'status':'PASS_DATA_DENSITY','before':before,'after':after,'route':route,'added_buildings':len(chosen),'metrics':actual['metrics'],'attempts':attempts,'plan':new,'visual_hold':True}
 return {'seed':plan['seed'],'status':'HOLD_DENSITY','before':coverage(paths[0],old,True),'after':None,'best_estimated_ratio':best,'attempts':attempts,'plan':copy.deepcopy(plan),'visual_hold':True}
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--plan',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args(argv)
 dest=a.out.resolve()
 if not dest.is_relative_to(Path.cwd().resolve()) or a.out.is_symlink() or dest.exists() or dest.suffix!='.json' or not dest.parent.is_dir():raise ValueError('Output must be new JSON inside cwd')
 r=infill(json.loads(a.plan.read_text()))
 with dest.open('xb') as f:f.write(json.dumps(r,indent=2).encode())
 return 0 if r['status']=='PASS_DATA_DENSITY' else 1
if __name__=='__main__':raise SystemExit(main())
