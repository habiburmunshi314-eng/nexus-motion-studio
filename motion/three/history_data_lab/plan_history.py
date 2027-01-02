from pathlib import Path
import sys,math,json,numpy as np
from source_guard import ROOT, verify_sources, new_output_directory, sha, publish_stage
import importlib, argparse, tempfile, shutil

def load_organic():
    verify_sources()
    source_root=ROOT/'upstream'/'sketch3d'
    if list(source_root.rglob('*.pyc')):raise ValueError('Unexpected upstream bytecode cache')
    previous_dont_write=sys.dont_write_bytecode
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(source_root))
    try:
        module=importlib.import_module('components.buildings.ensembles.streets')
        arch=importlib.import_module('components.buildings.arch_parts')
        if Path(module.__file__).resolve()!=source_root/'components/buildings/ensembles/streets.py' or Path(arch.__file__).resolve()!=source_root/'components/buildings/arch_parts.py':
            raise ValueError('Source import collision')
        return module.organic
    finally:
        sys.path.remove(str(source_root))
        sys.dont_write_bytecode=previous_dont_write
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union
def make(seed=2137):
 if type(seed) is not int or not 0<=seed<2**32:raise ValueError('Seed must be an unsigned 32-bit integer')
 organic=load_organic()
 r=np.random.default_rng(seed)
 s=organic([0,0],38,{'city_block':17,'chaos':.48,'lanes':1600,'thickness':13}, {'artery':5.2,'street':4.6,'lane':3.6},r,height=lambda x,z:0,wall=False,n_gates=3,plaza=True)
 roads=[q for q in s['lines'] if q['kind']=='street' and q['w']>0]
 road_area=unary_union([q['geom'].buffer(q['w']/2,cap_style=1,join_style=1) for q in roads])
 plaza=s['plaza']; occupied=road_area.union(plaza)
 plots=[]
 for ci,c in enumerate(s['cells']):
  if c.equals(plaza):continue
  ring=list(c.exterior.coords);edges=[]
  for a,b in zip(ring,ring[1:]):
   A=np.array(a);B=np.array(b);d=B-A;L=np.linalg.norm(d)
   if L<7:continue
   line=LineString([a,b]);cand=[q for q in roads if q['geom'].distance(line)<.15]
   if not cand:continue
   d=d/L;norm=np.array([-d[1],d[0]])
   if c.contains(Point((A+B)/2+norm*.4)):norm=-norm
   edges.append((L,A,B,d,norm))
  for L,A,B,d,n in sorted(edges,key=lambda x:-x[0]):
   if len([p for p in plots if p['cell']==ci])>=2:break
   for t in (.5,.30,.70):
    w=float(r.uniform(4.5,6.4));depth=float(r.uniform(5.0,7.6));X=A+(B-A)*t-n*(depth/2+3.2)
    corners=[X+d*i*w*.5+n*j*depth*.5 for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    box=Polygon(corners).buffer(.65,join_style=2)
    if not c.buffer(-.15).contains(box) or occupied.intersects(box):continue
    occupied=occupied.union(box)
    stories=int(r.choice([1,2,2,3],p=[.30,.30,.30,.10]));fh=float(r.uniform(2.65,2.9));trim=float(r.uniform(.28,.4))
    plot={'id':f'plot-{len(plots)}','cell':ci,'x':float(X[0]),'z':float(X[1]),'yaw':math.atan2(n[0],n[1]),'width':w,'depth':depth,'stories':stories,'height':stories*fh,'floorHeight':fh,'trim':trim,'gable':w*.5*float(r.uniform(.72,.99)),'doorX':float(r.uniform(-.12,.12)*w),'wallColor':int(r.choice([0xf6e6c9,0xe8dfca,0xdcd0aa,0xe2d3bd])),'roofColor':int(r.choice([0xe1c5ac,0xe8dfd2,0xd8d9bf])),'weathering':float(r.random()),'chimney':bool(r.random()>.3),'roofVariant':int(r.integers(0,3)),'front':(X+n*(depth/2)).tolist(),'outward':n.tolist(),'footprint':[x.tolist() for x in corners]}
    plots.append(plot);break
 if len(plots)<6:raise ValueError('Insufficient street-facing plots')
 lines=[{'points':list(q['geom'].coords),'width':q['w'],'rank':q['rank']} for q in roads]
 if not all(road_area.distance(Polygon(p['footprint']))>.35 for p in plots):raise ValueError('Building occupies reserved road lane')
 if any(not math.isfinite(v) for p in plots for v in [p['x'],p['z'],p['yaw'],p['width'],p['depth'],p['height']]):raise ValueError('Nonfinite geometry')
 for i,a in enumerate(plots):
  ap=Polygon(a['footprint'])
  if not ap.is_valid or ap.area<=0:raise ValueError('Invalid building footprint')
  for b in plots[i+1:]:
   if ap.distance(Polygon(b['footprint']))<.35:raise ValueError('Plot intersection or unsafe gap')
 return {'version':'historical-organic-v2','era':'medieval_europe','seed':seed,'kind':'market_town','plots':plots,'roads':lines,'plaza':list(plaza.exterior.coords),'roadArea':road_area.area,'plotsCount':len(plots),'minFootprintRoadClearance':min(road_area.distance(Polygon(p['footprint'])) for p in plots)}

def main(argv=None):
 parser=argparse.ArgumentParser(description="Generate deterministic, data-only history plan; no rendering or integration.")
 parser.add_argument('--seed',type=int,default=2137);parser.add_argument('--count',type=int,default=1);parser.add_argument('--out',type=Path,required=True);args=parser.parse_args(argv)
 if not 1<=args.count<=20 or not 0<=args.seed<2**32 or args.seed+args.count>2**32:raise ValueError('Invalid seed/count bound')
 destination=new_output_directory(args.out)
 stage=Path(tempfile.mkdtemp(prefix=".history-plan-",dir=destination.parent))
 try:
  outputs={}
  for seed in range(args.seed,args.seed+args.count):
   plan=make(seed)
   name=f'plan-{seed}.json';path=stage/name
   path.write_text(json.dumps(plan),encoding='utf-8')
   outputs[name]=sha(path)
  (stage/'meta.json').write_text(json.dumps({'outputs':outputs,'source':verify_sources()['sources']['sketch3d']},indent=2),encoding='utf-8')
  if destination.exists():raise ValueError('Output destination appeared during generation')
  publish_stage(stage,destination)
  return 0
 finally:
  if stage.exists():shutil.rmtree(stage)
if __name__=='__main__':
 raise SystemExit(main())
