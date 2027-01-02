"""Dormant history facade/metric-road specification. No renderer or native route."""
from __future__ import annotations
from pathlib import Path
from dataclasses import dataclass,asdict
import argparse,hashlib,importlib,json,math,random,sys,types,tempfile,shutil
import shapely
from shapely.geometry import Polygon,LineString,Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union,nearest_points

ROOT=Path(__file__).resolve().parent
PIN_SHA="635b698f3708dc933cb1439907d23c02fe9660ccaa5940ff962886d1d7b74a69"
COBBLE_WIDTH_M=.14
COBBLE_LENGTH_M=.12
COBBLE_JOINT_M=.012
CROWD_FREE_CORRIDOR_M=1.5
MIN_DOOR_COS=.7
SAFE_ROLES=frozenset(("wall_panel","window_reveal","window_frame","window_mullion","window_sill","window_shutter","door_reveal","door_frame","door_lintel","door_threshold","story_beam","corner_post","roof_plane","roof_eave","gable","plinth"))
EPS=1e-7

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_source(root=ROOT):
    root=Path(root).resolve();pin=root/'pinned_sources.json'
    if pin.is_symlink() or sha(pin)!=PIN_SHA:raise ValueError("Source manifest changed")
    m=json.loads(pin.read_text())
    for name,h in m['files'].items():
        rel=Path(name);p=root/rel
        if rel.is_absolute() or '..' in rel.parts or p.is_symlink() or not p.is_file() or sha(p)!=h:raise ValueError("Pinned source changed: "+name)
    return m
def load_grammar():
    """Import unchanged, verified source definitions; no Blender adapter or OSM downloads."""
    meta=verify_source();name='_nexus_history_facade_osm'
    if name not in sys.modules:
        pkg=types.ModuleType(name);pkg.__path__=[];sys.modules[name]=pkg
        for file in ('config.py','grammar.py'):
            path=ROOT/'upstream'/'osm'/file;data=path.read_bytes()
            if hashlib.sha256(data).hexdigest()!=meta['files']['upstream/osm/'+file]:raise ValueError('Source changed before load')
            modname=name+'.'+file[:-3];mod=types.ModuleType(modname);mod.__file__=str(path);mod.__package__=name
            sys.modules[modname]=mod;setattr(pkg,file[:-3],mod)
            exec(compile(data,str(path),'exec'),mod.__dict__)
    g=sys.modules[name+'.grammar'];cfg=sys.modules[name+'.config']
    source=ROOT/'upstream/osm/german_building_grammar_config.json'
    if sha(source)!=meta['files']['upstream/osm/german_building_grammar_config.json']:raise ValueError('Style source changed')
    j=json.loads(source.read_text());j['styles']=[s for s in j['styles'] if s['name']=='fachwerk_townhouse']
    if len(j['styles'])!=1:raise ValueError("Missing exact historic style")
    return g,cfg.ensure_config(j).styles[0]

def fnum(x):
    if type(x) not in (float,int) or not math.isfinite(x):raise ValueError("Nonfinite geometry input")
    return float(x)
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def norm(a):
    m=math.hypot(*a)
    if m<EPS:raise ValueError("Degenerate direction")
    return tuple(x/m for x in a)
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def scale(a,s):return (a[0]*s,a[1]*s)
def distance(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
@dataclass(frozen=True)
class Rect:
    x0:float;y0:float;x1:float;y1:float
    @property
    def area(self):return max(0,self.x1-self.x0)*max(0,self.y1-self.y0)
def overlap(a,b):
    return min(a.x1,b.x1)-max(a.x0,b.x0)>EPS and min(a.y1,b.y1)-max(a.y0,b.y0)>EPS
def inside(rect,w,h):
    return rect.x0>=-EPS and rect.y0>=-EPS and rect.x1<=w+EPS and rect.y1<=h+EPS and rect.area>EPS
def covers(rect,x,y):
    return rect.x0+EPS<x<rect.x1-EPS and rect.y0+EPS<y<rect.y1-EPS
def opening_bounds(a):
    return Rect(fnum(a['x0']),fnum(a['y0']),fnum(a['x1']),fnum(a['y1']))

def validate_openings(openings,w,h):
    rows=[]
    for a in openings:
        if a.get('kind') not in ('door','window'):raise ValueError('Unsupported aperture role')
        r=opening_bounds(a)
        if not inside(r,w,h):raise ValueError("Opening outside wall")
        if any(overlap(r,x) for x in rows):raise ValueError("Overlapping opening")
        rows.append(r)
    return rows

def split_wall(w,h,holes):
    """Closed physical wall panels around *existing* apertures; no overlay shell."""
    xs=sorted({0.,w,*[v for r in holes for v in (r.x0,r.x1)]})
    ys=sorted({0.,h,*[v for r in holes for v in (r.y0,r.y1)]})
    cells=[]
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(ys,ys[1:]):
            r=Rect(a,c,b,d)
            if r.area>EPS and not any(overlap(r,x) for x in holes):cells.append(r)
    if abs(sum(x.area for x in cells)+sum(x.area for x in holes)-w*h)>1e-5:raise ValueError("Wall area missing")
    if any(overlap(c,h) for c in cells for h in holes):raise ValueError("Wall blocks aperture")
    return cells

def trim_opening(a,w,h,all_holes):
    """Projecting jamb/sill/lintel frame rectangles only outside pre-existing opening."""
    r=opening_bounds(a);t=.085 if a['kind']=='window' else .10
    top=min(h,r.y1+.105);bottom=max(0,r.y0-.075)
    role='window_frame' if a['kind']=='window' else 'door_frame'
    parts=[(role,Rect(r.x0-t,r.y0,r.x0,r.y1)),(role,Rect(r.x1,r.y0,r.x1+t,r.y1)),
       ('window_sill' if a['kind']=='window' else 'door_threshold',Rect(r.x0-t,bottom,r.x1+t,r.y0)),
       ('window_frame' if a['kind']=='window' else 'door_lintel',Rect(r.x0-t,r.y1,r.x1+t,top))]
    out=[]
    for role,rect in parts:
        if rect.area<EPS:continue
        if role not in SAFE_ROLES or not inside(rect,w,h) or any(overlap(rect,other) for other in all_holes):raise ValueError("Trim projects into opening or outside wall")
        out.append({'role':role,'rect':asdict(rect),'outward_depth_m':.12 if role in ('window_sill','door_lintel') else .07})
    if any(overlap(Rect(**a['rect']),Rect(**b['rect'])) for i,a in enumerate(out) for b in out[i+1:]):raise ValueError("Trim self-intersection")
    return out

def historic_surface_details(slots,holes,trim,w,h,fh,floors,seed):
    """Original shallow historic detail placements outside all aperture intervals.
    Window shutters are placed open beside the jamb only; no fake filling of aperture.
    """
    r=random.Random(seed);details=[]
    reserved=[*holes,*[Rect(**q['rect']) for q in trim]]
    def add(role,rect,depth):
        if role not in SAFE_ROLES or not inside(rect,w,h) or any(overlap(rect,x) for x in reserved):return False
        details.append({'role':role,'rect':asdict(rect),'outward_depth_m':depth});reserved.append(rect);return True
    for a in slots:
        if a['kind']=='window' and a.get('shutter_open') is True:
            b=opening_bounds(a);sw=(b.x1-b.x0)*.36
            for x0,x1 in [(b.x0-.105-sw,b.x0-.105),(b.x1+.105,b.x1+.105+sw)]:
                add('window_shutter',Rect(x0,b.y0+.02,x1,b.y1-.02),.09)
    for floor in range(1,floors+1):
        y=min(h-.12,floor*fh-.065)
        band=Rect(0.,y-.095,w,y+.055)
        cuts=sorted({0.,w,*[v for q in reserved if min(q.y1,band.y1)-max(q.y0,band.y0)>EPS for v in (q.x0,q.x1)]})
        for lo,hi in zip(cuts,cuts[1:]):
            if hi-lo>.15:add('story_beam',Rect(lo,band.y0,hi,band.y1),.09)
    for cx in (.08,w-.08):
        add('corner_post',Rect(cx-.055,.15,cx+.055,h-.25),.10)
    # Low stone base is interrupted by actual door thresholds and other trims.
    band=Rect(0.,.025,w,.11)
    cuts=sorted({0.,w,*[v for q in reserved if min(q.y1,band.y1)-max(q.y0,band.y0)>EPS for v in (q.x0,q.x1)]})
    for lo,hi in zip(cuts,cuts[1:]):
        if hi-lo>.20:add('plinth',Rect(lo,band.y0,hi,band.y1),.06)
    return details

def frontage_source(plan,p):
    poly=orient(Polygon(p['footprint']),sign=1.)
    if not poly.is_valid or poly.area<EPS:raise ValueError("Invalid footprint")
    points=list(poly.exterior.coords)[:-1]
    roads=[LineString(r['points']) for r in plan['roads']]
    g,_=load_grammar()
    sides=[]
    for i,(a,b) in enumerate(zip(points,points[1:]+points[:1])):
        u=norm(sub(b,a));n=(u[1],-u[0]);mid=scale(add(a,b),.5)
        sides.append({'side':i,'a':a,'b':b,'normal':n,'width':distance(a,b),'mid':mid})
    footprints={q['id']:Polygon(q['footprint']) for q in plan['plots'] if q['id']!=p['id']}
    candidates=[]
    for side in sides:
        mid=side['mid'];n=side['normal']
        for road in roads:
            ref=tuple(nearest_points(Point(mid),road)[1].coords[0])
            if distance(ref,mid)<1.2 or distance(ref,mid)>12:continue
            cos=dot(n,norm(sub(ref,mid)))
            if cos<MIN_DOOR_COS:continue
            idx=g._street_facing_side_index([(x,z,0.) for x,z in points],{'grammar:street:point':f'{ref[0]},{ref[1]}'})
            if idx!=side['side']:continue
            corridor=LineString([mid,ref]).buffer(.60,cap_style=2)
            if any(corridor.intersects(other) for other in footprints.values()):continue
            # preserve the author-planned street-facing direction where it is genuinely clear;
            # choose a different facade when the original reference is geometrically invalid.
            author=dot(n,tuple(p['outward']))
            score=distance(mid,ref)+(1-cos)*4+(1-author)*1.4
            candidates.append((score,idx,ref,cos))
    if not candidates:raise ValueError("No street-facing clear entrance")
    _,idx,reference,cos=min(candidates,key=lambda x:(x[0],x[1],x[2]))
    return points,sides,idx,reference,cos

def preexisting_intervals(sides,front_idx,p,seed):
    """Historic source determines candidate opening plan; output is independent immutable intervals.
    Caller may instead provide explicit already-authored intervals to compile_facades exactly.
    """
    g,style=load_grammar();r=random.Random(seed)
    fh=fnum(p['floorHeight']);floors=int(p['stories']);height=fh*floors
    if floors not in (1,2,3) or not 2.45<=fh<=3.1:raise ValueError('Historical storey dimensions invalid')
    result={}
    for side in sides:
        w=side['width'];slots=[]
        if side['side']==front_idx:
            door_w=1.02;door_h=2.10;door_center=w*.5+max(-.28,min(.28,fnum(p.get('doorX',0))))
            slots.append({'kind':'door','x0':door_center-door_w/2,'x1':door_center+door_w/2,'y0':.10,'y1':.10+door_h})
        # Exact Apache historical fachwerk offset rule; vary shutters/ornament by deterministic seed.
        ww=float(style.window.width);wh=float(style.window.height);margin=max(.42,float(style.window.min_margin));spacing=float(style.window.spacing)
        for floor in range(floors):
            for x in g.window_offsets(w,ww,spacing,margin):
                low=floor*fh+float(style.window.sill_height)
                a={'kind':'window','x0':float(x-ww/2),'x1':float(x+ww/2),'y0':low,'y1':low+wh,'shutter_open':bool(r.randrange(2))}
                rect=opening_bounds(a)
                padded=Rect(rect.x0-.13,rect.y0-.13,rect.x1+.13,rect.y1+.13)
                if padded.x0<.04 or padded.x1>w-.04 or padded.y1>height or any(overlap(padded,Rect(opening_bounds(q).x0-.14,opening_bounds(q).y0-.10,opening_bounds(q).x1+.14,opening_bounds(q).y1+.10)) for q in slots):continue
                slots.append(a)
        # Narrow historic front can have one modest window offset from a wide door.
        # Prefer the exact source positions; only if no window fits, allocate a smaller
        # historically scaled 0.70–0.85m opening with verified jamb clearance.
        if not any(a['kind']=='window' for a in slots):
            for floor in range(floors):
                if any(a['kind']=='window' for a in slots):break
                for center in (w*.17,w*.83,w*.25,w*.75,w*.50):
                    aw=min(.85,max(.70,w*.15));low=floor*fh+.95
                    a={'kind':'window','x0':center-aw/2,'x1':center+aw/2,'y0':low,'y1':low+1.04,'shutter_open':bool(r.randrange(2))}
                    rect=opening_bounds(a);pad=Rect(rect.x0-.14,rect.y0-.12,rect.x1+.14,rect.y1+.12)
                    if inside(pad,w,height) and not any(overlap(pad,Rect(opening_bounds(q).x0-.12,opening_bounds(q).y0-.10,opening_bounds(q).x1+.12,opening_bounds(q).y1+.10)) for q in slots):
                        slots.append(a);break
        if sum(a['kind']=='window' for a in slots)<1:raise ValueError("Blank facade")
        result[str(side['side'])]=slots
    return result

def compile_facades(plan,p,seed,existing_intervals=None,_context=None):
    coords,sides,front_idx,reference,cos=frontage_source(plan,p)
    original=existing_intervals if existing_intervals is not None else preexisting_intervals(sides,front_idx,p,seed)
    if set(original)!=set(str(x['side']) for x in sides):raise ValueError('Must supply every exterior side opening list')
    fh=fnum(p['floorHeight']);floors=int(p['stories']);h=fh*floors
    if not 2.45<=fh<=3.1 or floors not in (1,2,3) or abs(h-fnum(p['height']))>1e-5:raise ValueError('Storey mismatch')
    facades=[];aperture_samples=0;trim_count=0;entrance=None
    for side in sides:
        w=side['width'];slots=original[str(side['side'])]
        holes=validate_openings(slots,w,h)
        if not holes or not any(a['kind']=='window' for a in slots):raise ValueError('Blank side without justified role')
        panels=split_wall(w,h,holes);trim=[]
        for a,hole in zip(slots,holes):
            trim.extend(trim_opening(a,w,h,holes))
            for u in (.22,.5,.78):
                for v in (.25,.55,.80):
                    x=hole.x0+u*(hole.x1-hole.x0);y=hole.y0+v*(hole.y1-hole.y0)
                    if any(covers(c,x,y) for c in panels):raise ValueError('Actual aperture obstruction')
                    aperture_samples+=1
            if a['kind']=='door':
                if side['side']!=front_idx or entrance is not None:raise ValueError("Unexpected non-primary entrance")
                if not .85<=hole.x1-hole.x0<=1.2 or not 1.9<=hole.y1-hole.y0<=2.3 or hole.y0>.12:raise ValueError('Door scale invalid')
                u=norm(sub(side['b'],side['a']));entrance=add(side['a'],scale(u,(hole.x0+hole.x1)/2))
        trim.extend(historic_surface_details(slots,holes,trim,w,h,fh,floors,seed+side['side']))
        if any(overlap(Rect(**a['rect']),Rect(**b['rect'])) for i,a in enumerate(trim) for b in trim[i+1:]):raise ValueError('Adjacent trim intersection')
        if any(overlap(Rect(**a['rect']),hole) for a in trim for hole in holes):raise ValueError('Detail blocks actual aperture')
        trim_count+=len(trim)
        facades.append({**side,'wall_panels':[asdict(x) for x in panels],'preexisting_openings':slots,'trim':trim,'wall_thickness_m':.28,'role':'street-front' if side['side']==front_idx else 'secondary-facade'})
    if entrance is None:raise ValueError("Primary entrance missing")
    # Camera/entrance access test. Camera on nearest roadway; actual clear ray + 0.30m actor radius.
    footprints=(_context or {}).get('footprints') or {q['id']:Polygon(q['footprint']) for q in plan['plots']}
    route=LineString([entrance,reference]);corridor=route.buffer(.3,cap_style=2)
    if any(corridor.intersects(other) for key,other in footprints.items() if key!=p['id']):raise ValueError("Entrance corridor collision")
    door_view=norm(sub(reference,entrance))
    if dot(door_view,sides[front_idx]['normal'])<MIN_DOOR_COS:raise ValueError("Door camera sees wrong wall")
    # Gabled roof specification, real ridge/eave geometry in local coordinates (not native rendered).
    width=fnum(p['width']);depth=fnum(p['depth']);rise=fnum(p['gable']);pitch=math.degrees(math.atan2(rise,width/2))
    if not 27<=pitch<=51 or width<3 or depth<3:raise ValueError("Historical roof pitch or scale invalid")
    ridge=h+rise;eave=h-.28*rise/(width/2)
    vertices=[[-width/2-.28,eave,-depth/2-.28],[0,ridge,-depth/2-.28],[0,ridge,depth/2+.28],[-width/2-.28,eave,depth/2+.28],[width/2+.28,eave,-depth/2-.28],[width/2+.28,eave,depth/2+.28]]
    roofs={'pitch_deg':pitch,'ridge_m':ridge,'eave_m':eave,'overhang_m':.28,'vertices_local':vertices,'faces':[[0,1,2,3],[1,4,5,2]],'role':'roof_plane'}
    return {'id':p['id'],'facades':facades,'frontage_index':front_idx,'street_camera_point':reference,'entrance':entrance,'entrance_alignment':cos,'aperture_samples':aperture_samples,'trim_count':trim_count,'roof':roofs,'source_intervals_unchanged':original=={str(x['side']):x['preexisting_openings'] for x in facades}}

def road_uv(plan):
    """Metric across/along source convention plus world-XZ phase for all actual paving geometry.
    The latter prevents UV restart at intersections, bends, and separate parcels.
    """
    if not plan.get('roads'):raise ValueError("No roads")
    out=[];derivative_count=0;max_err=0.;phase_checks=0;union_parts=[]
    footprints=[Polygon(p['footprint']) for p in plan['plots']]
    tile_m=1.12 # eight 14 cm setts across; 12 cm along means separate directional periods.
    along_tile_m=.96
    def global_uv(p):return (p[0]/tile_m,p[1]/along_tile_m)
    coord_map={}
    for r in plan['roads']:
        w=fnum(r['width'])
        if w<CROWD_FREE_CORRIDOR_M:raise ValueError("Insufficient actor corridor")
        pts=[tuple(fnum(x) for x in p) for p in r['points']]
        if any(len(p)!=2 for p in pts) or len(pts)<2:raise ValueError('Invalid road polyline')
        line=LineString(pts);clear=line.buffer(CROWD_FREE_CORRIDOR_M/2,cap_style=1,join_style=1)
        union_parts.append(line.buffer(w/2,cap_style=1,join_style=1))
        if any(clear.intersects(p) for p in footprints):raise ValueError("Road actor corridor intersects building")
        # One ribbon per centreline, cumulative station s stays continuous at joins.
        s=0.;sections=[];prev=None
        for a,b in zip(pts,pts[1:]):
            d=distance(a,b);u=norm(sub(b,a));n=(-u[1],u[0])
            if d<EPS:raise ValueError("Degenerate road segment")
            quad=[add(a,scale(n,-w/2)),add(a,scale(n,w/2)),add(b,scale(n,w/2)),add(b,scale(n,-w/2))]
            station_uv=[[-w/2,s],[w/2,s],[w/2,s+d],[-w/2,s+d]]
            globaluv=[global_uv(v) for v in quad]
            for i,j in [(0,1),(1,2),(2,3),(3,0),(0,2)]:
                met=distance(quad[i],quad[j])
                dx=(globaluv[j][0]-globaluv[i][0])*tile_m;dz=(globaluv[j][1]-globaluv[i][1])*along_tile_m
                err=abs(math.hypot(dx,dz)-met)/met
                max_err=max(max_err,err);derivative_count+=1
                if err>.05:raise ValueError("Metric paving stretched")
            if prev is not None:
                if abs(prev-s)>EPS:raise ValueError("Road station phase discontinuity")
                phase_checks+=1
            for v in (a,b):
                key=tuple(round(x,6) for x in v);uv=global_uv(key)
                if key in coord_map:
                    if uv!=coord_map[key]:raise ValueError('Intersection phase mismatch')
                    phase_checks+=1
                coord_map[key]=uv
            sections.append({'vertices_xz':quad,'road_metric_uv':station_uv,'global_paving_uv':globaluv,'station_start_m':s,'station_end_m':s+d})
            prev=s+d;s+=d
        out.append({'width_m':w,'centerline':pts,'sections':sections,'length_m':s})
    # Actual unified pavement geometry: constrained triangulation of the entire road union.
    # No overlapping per-segment road boxes and no holes between mitered sections.
    if plan.get('plaza'):
        plaza=Polygon(plan['plaza'])
        if not plaza.is_valid:raise ValueError("Invalid plaza polygon")
        union_parts.append(plaza)
    union=unary_union(union_parts)
    if not union.is_valid:raise ValueError("Invalid road polygon union")
    if any(union.intersects(p) for p in footprints):raise ValueError("Road/plaza surface intersects building footprint")
    polygons=[union] if union.geom_type=='Polygon' else list(union.geoms)
    vertices=[];uvs=[];faces=[];index={};triangle_area=0.;mesh_derivatives=0
    for poly in polygons:
        for tri in shapely.constrained_delaunay_triangles(poly).geoms:
            corners=list(tri.exterior.coords)[:-1]
            if len(corners)!=3 or tri.area<=EPS or not poly.buffer(EPS).covers(tri):raise ValueError("Invalid pavement triangle")
            corners=[tuple(float(x) for x in a) for a in corners];ids=[]
            for x in corners:
                if x not in index:
                    index[x]=len(vertices);vertices.append(x);uvs.append(global_uv(x))
                else:
                    if uvs[index[x]]!=global_uv(x):raise ValueError("Joined mesh UV phase mismatch")
                    phase_checks+=1
                ids.append(index[x])
            faces.append(ids);triangle_area+=tri.area
            for i,j in [(0,1),(1,2),(2,0)]:
                a,b=corners[i],corners[j];u,v=uvs[ids[i]],uvs[ids[j]]
                physical=distance(a,b);metric=math.hypot((v[0]-u[0])*tile_m,(v[1]-u[1])*along_tile_m)
                if physical<EPS:raise ValueError("Collapsed pavement triangle edge")
                err=abs(metric-physical)/physical;max_err=max(max_err,err);mesh_derivatives+=1
                if err>.05:raise ValueError("Unified pavement UV distorted")
    if abs(triangle_area-union.area)>max(.0001,union.area*1e-8):raise ValueError("Pavement triangles overlap or have holes")
    mesh={'vertices_xz':vertices,'global_paving_uv':uvs,'triangles':faces,'area_m2':union.area,'triangulated_area_m2':triangle_area,'surface_y_m':0.,'pitch_lod':'flat analytic plan only'}
    return {'roads':out,'pavement_mesh':mesh,'road_section_uv_derivative_tests':derivative_count,'pavement_uv_derivative_tests':mesh_derivatives,'physical_uv_derivative_tests':derivative_count+mesh_derivatives,'metric_uv_max_error':max_err,'continuous_phase_checks':phase_checks,'cobble_m':[COBBLE_WIDTH_M,COBBLE_LENGTH_M],'joint_m':COBBLE_JOINT_M,'paving_period_m':[tile_m,along_tile_m],'actor_corridor_width_m':CROWD_FREE_CORRIDOR_M,'phase_mode':'global-world-xz; station coordinates as metadata'}

def route_density(facades,roads):
    """Measure actual source road segments; do not claim a dense visible route from total count."""
    candidates=[]
    for rid,r in enumerate(roads):
        for sid,(a,b) in enumerate(zip(r['centerline'],r['centerline'][1:])):
            length=distance(a,b)
            if length<8:continue
            tangent=norm(sub(b,a));n=(tangent[1],-tangent[0]);spans=[[],[]]
            for building in facades:
                front=building['facades'][building['frontage_index']]
                tang=norm(sub(front['b'],front['a']))
                if abs(dot(tangent,tang))<.78:continue
                delta=sub(front['mid'],a);signed=dot(delta,n);lat=abs(signed)
                if lat>r['width_m']/2+3.0 or lat<.4:continue
                if dot(front['normal'],scale(n,-1 if signed>0 else 1))<.7:continue
                lo,hi=sorted(dot(sub(x,a),tangent) for x in (front['a'],front['b']))
                lo=max(0.,lo);hi=min(length,hi)
                if hi>lo:spans[0 if signed>0 else 1].append((lo,hi))
            def union_length(ls):
                value=0.;end=-1.
                for lo,hi in sorted(ls):
                    if hi>end:value+=hi-max(lo,end);end=hi
                return value
            coverage=sum(union_length(ls) for ls in spans)/(2*length)
            candidates.append({'road':rid,'segment':sid,'length_m':length,'frontage_coverage':coverage})
    return sorted(candidates,key=lambda r:(-r['frontage_coverage'],-r['length_m'],r['road'],r['segment']))

def compile_plan(plan,seed):
    if type(seed) is not int or not 0<=seed<2**32:raise ValueError("Invalid seed")
    if plan.get('version')!='historical-organic-v2' or plan.get('era')!='medieval_europe':raise ValueError("Unsupported plan type")
    if not 6<=len(plan.get('plots',[]))<=32:raise ValueError("Unsupported bounded density")
    ctx={'footprints':{p['id']:Polygon(p['footprint']) for p in plan['plots']}}
    if len(ctx['footprints'])!=len(plan['plots']):raise ValueError('Duplicate building identity')
    polygons=list(ctx['footprints'].values())
    if any(not p.is_valid or p.area<=EPS for p in polygons):raise ValueError('Invalid building footprint')
    if any(a.distance(b)<.35 for i,a in enumerate(polygons) for b in polygons[i+1:]):raise ValueError('Intersecting or unsafe building footprints')
    facades=[compile_facades(plan,p,seed+i,_context=ctx) for i,p in enumerate(plan['plots'])]
    roads=road_uv(plan)
    # Measured street-front coverage lower bound from all aligned building fronts vs. all route length,
    # not a claim that every camera has dense visible foreground.
    total_front=sum(b['facades'][b['frontage_index']]['width'] for b in facades)
    total_road=sum(r['length_m'] for r in roads['roads']);density=route_density(facades,roads['roads']);best=density[0] if density else None
    return {'schema':'historical-facade-road-data-v1','seed':seed,'buildings':facades,'road_data':roads,'metrics':{'building_count':len(facades),'opening_sample_checks':sum(x['aperture_samples'] for x in facades),'trim_shape_count':sum(x['trim_count'] for x in facades),'minimum_entrance_alignment':min(x['entrance_alignment'] for x in facades),'frontage_length_m':total_front,'road_length_m':total_road,'frontage_ratio_all_roads_lower_bound':total_front/(2*total_road),'uv_derivative_checks':roads['physical_uv_derivative_tests'],'uv_max_relative_error':roads['metric_uv_max_error'],'phase_checks':roads['continuous_phase_checks'],'pavement_triangle_count':len(roads['pavement_mesh']['triangles']),'best_local_frontage':best,'local_dense_candidate':bool(best and best['frontage_coverage']>=.6 and best['length_m']>=25),'visible_dense_route_acceptance':False,'visual_route_hold':True}}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--plan',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ns=ap.parse_args()
    dest=ns.out.resolve();cwd=Path.cwd().resolve()
    if not dest.is_relative_to(cwd) or ns.out.is_symlink() or dest.exists() or dest.suffix!='.json' or not dest.parent.is_dir():raise ValueError('Output must be a new JSON file inside cwd')
    plan=json.loads(ns.plan.read_text());data=compile_plan(plan,plan.get('seed'))
    raw=json.dumps(data,indent=2).encode()
    with dest.open('xb') as f:f.write(raw)
