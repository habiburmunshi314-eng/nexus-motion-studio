"""Original geometry-only visual timber frame graph, not structural engineering or native route."""
from __future__ import annotations
import hashlib,math,random
from collections import Counter,defaultdict
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
import shapely
EPS=1e-7
MIN_OPEN=.035
MIN_TRIM=.012
MIN_BEARING=.055
def require(v,m):
    if not v:raise ValueError(m)
def rect(r):return box(r['x0'],r['y0'],r['x1'],r['y1'])
def polygon(g):return [[float(x),float(y)] for x,y in list(g.exterior.coords)[:-1]]
def seeded(*parts):return random.Random(int(hashlib.sha256(':'.join(map(str,parts)).encode()).hexdigest()[:16],16))
def bearing(a,b):
    # True common edge, not merely overlapping AABB or near endpoints.
    q=a.boundary.intersection(b.boundary)
    if q.length<MIN_BEARING-EPS:return None
    center=q.interpolate(.5,normalized=True)
    return {'point':[float(center.x),float(center.y)],'length_m':float(q.length)}
def candidate_rect(x,w,y0,y1):return box(x-w/2,y0,x+w/2,y1)
def clean(g,holes,trims,anchors=(),members=()):
    if not g.is_valid or g.area<EPS:return False
    if any(g.distance(h)<MIN_OPEN-EPS for h in holes):return False
    skip=set(anchors)
    if any(i not in skip and g.distance(t)<MIN_TRIM-EPS for i,t in trims):return False
    if any(g.intersection(p).area>EPS for p in members):return False
    return True
def rail_pairs(f,p):
    rows=[(i,rect(t['rect'])) for i,t in enumerate(f['trim']) if t['role']=='story_beam']
    # Only reuse exact existing rail pairs with matching real end support across one upper story.
    for i,low in rows:
        for j,high in rows:
            ax,ay,bx,by=low.bounds;cx,cy,dx,dy=high.bounds
            if cy-by<1.8 or cy-by>3.12 or abs(ax-cx)>EPS or abs(bx-dx)>EPS or bx-ax<2.4:continue
            if abs((cy-by)+.15-p['floorHeight'])>.23:continue
            yield (i,low,j,high)
def build_section(f,p,bid,seed,pair):
    lowid,low,highid,high=pair
    x0,_,x1,y0=low.bounds;_,y1,_,_=high.bounds
    holes=[rect(r) for r in f['preexisting_openings']];trims=[(i,rect(t['rect'])) for i,t in enumerate(f['trim'])]
    rng=seeded(seed,bid,f['side'],lowid,highid)
    anchors=[lowid,highid];w=rng.choice((.12,.14,.16))
    members={'lower':low,'upper':high};roles={'lower':'source_rail','upper':'source_rail'}
    # Source rails already present; require exact end posts flush with both rail ends.
    end=[x0+w/2,x1-w/2];posts=[]
    for x in end:
        g=candidate_rect(x,w,y0,y1)
        if not clean(g,holes,trims,anchors,members.values()):return None
        if not bearing(g,low) or not bearing(g,high):return None
        posts.append((x,g))
    # Add a limited number of actual wall piers, avoiding continuous window/shutter columns.
    # Generate candidates from the true free intervals rather than floating arbitrary accents.
    forbidden=[t for i,t in trims if i not in anchors and t.bounds[1]<y1-EPS and t.bounds[3]>y0+EPS]
    forbidden.extend(h for h in holes if h.bounds[1]<y1 and h.bounds[3]>y0)
    xs=sorted({x0+w/2,x1-w/2,*[max(x0+w/2,min(x1-w/2,v)) for b in forbidden for v in (b.bounds[0]-w/2-MIN_TRIM,b.bounds[2]+w/2+MIN_TRIM)]})
    candidates=[(a+b)/2 for a,b in zip(xs,xs[1:]) if b-a>.08]+[x0+(x1-x0)*k/10 for k in range(2,9)]
    rng.shuffle(candidates)
    for x in candidates:
        if min(abs(x-q) for q,_ in posts)<.65:continue
        if len(posts)>=min(5,int((x1-x0)//.8)+1):break
        g=candidate_rect(x,w,y0,y1)
        if clean(g,holes,trims,anchors,[low,high,*[q for _,q in posts]]) and bearing(g,low) and bearing(g,high):posts.append((x,g))
    posts.sort(key=lambda v:v[0])
    for k,(_,g) in enumerate(posts):members[f'post{k}']=g;roles[f'post{k}']='post'
    # Knee braces are physically clipped against post and rail faces. Endpoints meet a real member.
    brace_specs=[]
    for k in range(len(posts)-1):
        a=posts[k][1].bounds[2];b=posts[k+1][1].bounds[0]
        if b-a<.34:continue
        bay=box(a,y0,b,y1)
        options=[]
        for side in (0,1):
            edge=a if side==0 else b;sgn=1 if side==0 else -1;post=f'post{k+side}'
            for upper in (False,True):
                rail='upper' if upper else 'lower';ey=y1 if upper else y0;sy=-1 if upper else 1
                for dx in (.42,.56,.72,.90,1.10):
                    if dx>b-a-.09:continue
                    for angle in (38,45,52,60):
                        dy=dx*math.tan(math.radians(angle))
                        if dy>.98 or dy<.27 or dy>y1-y0-.1:continue
                        start=(edge,ey+sy*dy);finish=(edge+sgn*dx,ey)
                        ux=(finish[0]-start[0]);uy=(finish[1]-start[1]);ln=math.hypot(ux,uy);u=(ux/ln,uy/ln)
                        line=LineString([(start[0]-.10*u[0],start[1]-.10*u[1]),(finish[0]+.10*u[0],finish[1]+.10*u[1])])
                        g=line.buffer(.0475,cap_style=2).intersection(bay)
                        if g.geom_type!='Polygon' or g.area<.025 or not clean(g,holes,trims,anchors,members.values()):continue
                        q=bearing(g,members[post]);r=bearing(g,members[rail])
                        if not q or not r:continue
                        # Correct bearing at both ends; not an arbitrary nearest-neighbor attachment.
                        options.append((post,rail,g,angle,round(dx,2),round(dy,3),side,upper))
        rng.shuffle(options)
        # Seed-varying placement, use one or two disjoint braces per bay if geometry permits.
        target=1+int(rng.random()<.35);chosen=0
        for post,rail,g,angle,dx,dy,side,upper in options:
            if chosen>=target:break
            if any(g.distance(s[2])<.035-EPS for s in brace_specs):continue
            if not clean(g,holes,trims,anchors,members.values()):continue
            id=f'brace{len(brace_specs)}';members[id]=g;roles[id]='brace'
            brace_specs.append((id,post,g,rail,angle,dx,dy,side,upper));chosen+=1
    if not brace_specs:return None
    expected={}
    for id in members:
        if roles[id]=='post':expected[id]=['lower','upper']
    for id,post,g,rail,*_ in brace_specs:expected[id]=[post,rail]
    joints=[]
    for id,neighbors in expected.items():
        for other in neighbors:
            contact=bearing(members[id],members[other]);require(contact,'Not a real bearing contact')
            joints.append({'member':id,'anchor':other,**contact})
    # Every new member has 2 real joined ends, both rails connected to end posts, and no overlap.
    require(len(joints)==(len(posts)+len(brace_specs))*2,'Orphan member endpoint')
    for a,g in members.items():
        for b,h in members.items():
            if a<b:require(g.intersection(h).area<=EPS,'Member geometry intersects')
    connections=defaultdict(set)
    for q in joints:connections[q['member']].add(q['anchor']);connections[q['anchor']].add(q['member'])
    seen={'lower'};stack=['lower']
    while stack:
        a=stack.pop()
        for q in connections[a]-seen:seen.add(q);stack.append(q)
    require(seen==set(members),'Disconnected timber graph')
    require(all(len(connections[n])>=2 for n in members),'Orphan timber element')
    # Both source rail terminal ranges have a physical supporting post in contact.
    require(abs(posts[0][1].bounds[0]-x0)<EPS and abs(posts[-1][1].bounds[2]-x1)<EPS,'Unanchored source rail terminal')
    return {'building':bid,'side':f['side'],'sourceRailIndices':[lowid,highid],'sourceRailEnds':[x0,x1],'members':[{'id':id,'role':roles[id],'polygon_xy':polygon(g),'depth_m':.09 if roles[id]=='source_rail' else .10,'source_trim_index':lowid if id=='lower' else highid if id=='upper' else None} for id,g in members.items()],'joints':joints,'braceStyles':[{'id':id,'angle_deg':angle,'run_m':dx,'rise_m':dy,'side':side,'upper':upper} for id,post,g,rail,angle,dx,dy,side,upper in brace_specs],'visualHold':True}
def mesh_member(g,depth):
    # Original manifold extrusion in facade-local metres. No CAD or model runtime.
    require(g.geom_type=='Polygon' and g.is_valid and not g.interiors and g.area>EPS and math.isfinite(depth) and depth>0,'Invalid extrusion input')
    g=orient(g,sign=1.);xy=list(g.exterior.coords)[:-1];verts=[];index={};faces=[]
    def vid(x,y,z):
        k=(float(x),float(y),float(z))
        if k not in index:index[k]=len(verts);verts.append(k)
        return index[k]
    for t in shapely.constrained_delaunay_triangles(g).geoms:
        require(t.area>EPS and g.buffer(EPS).covers(t),'Invalid timber triangle')
        pts=list(orient(t,sign=1.).exterior.coords)[:-1]
        require(len(pts)==3,'Invalid timber triangulation')
        lo=[vid(x,y,0.) for x,y in pts];hi=[vid(x,y,depth) for x,y in pts]
        faces.extend([list(reversed(lo)),hi])
    for (x,y),(u,v) in zip(xy,xy[1:]+xy[:1]):
        a,b,c,d=vid(x,y,0.),vid(u,v,0.),vid(u,v,depth),vid(x,y,depth)
        faces.extend([[a,b,c],[a,c,d]])
    edges=Counter();vol=0.;origin=verts[0]
    for ids in faces:
        for a,b in zip(ids,ids[1:]+ids[:1]):edges[tuple(sorted((a,b)))]+=1
        a,b,c=[[verts[i][j]-origin[j] for j in range(3)] for i in ids]
        cross=(b[1]*c[2]-b[2]*c[1],b[2]*c[0]-b[0]*c[2],b[0]*c[1]-b[1]*c[0])
        vol+=sum(a[k]*cross[k] for k in range(3))/6
    require(all(n==2 for n in edges.values()),'Nonmanifold timber mesh')
    require(abs(vol-g.area*depth)<max(1e-9,g.area*depth*1e-7),'Timber mesh volume mismatch')
    return {'vertices_xyz':verts,'triangles':faces,'volume_m3':vol,'edgeManifoldChecks':len(edges)}

def finalize_geometry(sections,facades):
    lookup={(b['id'],f['side']):f for b in facades['buildings'] for f in b['facades']}
    by_face=defaultdict(list);mesh_count=tris=edge_checks=joint_count=0;min_open=float('inf');min_trim=float('inf');min_area=float('inf');rail_ids=set()
    for s in sections:
        key=(s['building'],s['side']);src=lookup[key];holes=[rect(q) for q in src['preexisting_openings']]
        pgs={m['id']:Polygon(m['polygon_xy']) for m in s['members']};md={m['id']:m for m in s['members']}
        for m in s['members']:
            g=pgs[m['id']]
            if m['role']=='source_rail':
                rid=m['source_trim_index'];rail_ids.add((key,rid));actual=src['trim'][rid]
                require(actual['role']=='story_beam' and g.equals(rect(actual['rect'])),'Source rail geometry changed')
                m['depth_m']=actual['outward_depth_m'];continue
            require(all(g.distance(h)>=MIN_OPEN-EPS for h in holes),'New member opening clearance')
            min_open=min(min_open,*[g.distance(h) for h in holes])
            for i,t in enumerate(src['trim']):
                if i in s['sourceRailIndices']:continue
                d=g.distance(rect(t['rect']));require(d>=MIN_TRIM-EPS,'New member trim clearance');min_trim=min(min_trim,d)
            for other in by_face[key]:require(g.intersection(other).area<=EPS,'Cross-story member overlap')
            by_face[key].append(g)
            m['mesh']=mesh_member(g,m['depth_m']);mesh_count+=1;tris+=len(m['mesh']['triangles']);edge_checks+=m['mesh']['edgeManifoldChecks']
        for q in s['joints']:
            a,b=pgs[q['member']],pgs[q['anchor']];contact=bearing(a,b)
            require(contact and abs(q['length_m']-contact['length_m'])<EPS,'Joint actual boundary mismatch')
            q['bearingArea_m2']=q['length_m']*min(md[q['member']]['depth_m'],md[q['anchor']]['depth_m'])
            require(q['bearingArea_m2']>=.0045,'Insufficient real extrusion bearing area')
            min_area=min(min_area,q['bearingArea_m2']);joint_count+=1
    return {'uniqueSourceRails':len(rail_ids),'nativeMeshSpecs':mesh_count,'meshTriangles':tris,'manifoldEdgeChecks':edge_checks,'actualExtrusionJointChecks':joint_count,'minimumOpeningClearance_m':min_open if mesh_count else None,'minimumNonanchorTrimClearance_m':min_trim if mesh_count else None,'minimumBearingArea_m2':min_area if joint_count else None}

def compile_joinery(plan,facades,*,lab_only=False):
    require(lab_only is True,'Dormant joinery lab only')
    require(plan.get('version')=='historical-organic-v2' and plan.get('era')=='medieval_europe' and facades.get('schema')=='historical-facade-road-data-v1' and plan.get('seed')==facades.get('seed'),'Historic plan mismatch')
    ids=[p['id'] for p in plan['plots']];fids=[q['id'] for q in facades['buildings']];require(len(ids)==len(set(ids))==len(fids)==len(set(fids)) and set(ids)==set(fids),'Historic facade identity mismatch')
    plots={p['id']:p for p in plan['plots']};sections=[];eligible=0;held=0;buildings=set()
    for b in facades['buildings']:
        p=plots[b['id']]
        for f in b['facades']:
            pairs=list(rail_pairs(f,p));eligible+=len(pairs)
            for pair in pairs:
                q=build_section(f,p,b['id'],plan['seed'],pair)
                if q is None:held+=1;continue
                sections.append(q);buildings.add(b['id'])
    metrics=finalize_geometry(sections,facades);roles=Counter(m['role'] for s in sections for m in s['members']);angles=Counter(t['angle_deg'] for s in sections for t in s['braceStyles'])
    # Never force floating geometry when exact clear connections are unavailable.
    return {'schema':'historic-joinery-graph-v1','seed':plan['seed'],'status':'PASS_DATA_JOINERY' if len(sections)>=3 and len(buildings)>=2 and len(angles)>=2 else 'HOLD_JOINERY','eligibleSections':eligible,'acceptedSections':len(sections),'heldSections':held,'buildingsWithFrames':len(buildings),'roles':dict(roles),'angleCounts':dict(angles),'joints':sum(len(s['joints']) for s in sections),'minBearing_m':min((q['length_m'] for s in sections for q in s['joints']),default=0.),'visualHold':True,'geometryMetrics':metrics,'sections':sections}

def main():
    import argparse,json
    from pathlib import Path
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--lab-only',action='store_true')
    a=ap.parse_args()
    out=a.out.resolve();require(a.lab_only and out.is_relative_to(Path.cwd().resolve()) and out.suffix=='.json' and not out.exists() and not a.out.is_symlink() and out.parent.is_dir(),'Need new isolated output and explicit lab-only mode')
    d=json.loads(a.input.read_text());r=compile_joinery(d['plan'],d['facade'],lab_only=True)
    require(r['status']=='PASS_DATA_JOINERY','Joinery held, no output permitted')
    with out.open('x') as f:json.dump(r,f)
if __name__=='__main__':main()
