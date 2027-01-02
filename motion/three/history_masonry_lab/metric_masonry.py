"""Original non-tiled metre-scale masonry PBR arrays. Dormant data-only lab."""
from __future__ import annotations
import hashlib,math
import numpy as np
from collections import Counter
STYLES={
 'limestone':{'row':(.15,.24),'width':(.20,.42),'palette':(.40,.37,.31),'mortar':(.26,.24,.21),'relief':(.010,.024)},
 'grey_rubble':{'row':(.12,.23),'width':(.17,.40),'palette':(.30,.30,.28),'mortar':(.22,.22,.20),'relief':(.012,.028)},
 'sandstone':{'row':(.18,.28),'width':(.25,.52),'palette':(.43,.36,.28),'mortar':(.26,.24,.20),'relief':(.008,.019)},
}
def require(v,m):
 if not v:raise ValueError(m)
def rng_for(*p):return np.random.default_rng(int(hashlib.sha256(':'.join(map(str,p)).encode()).hexdigest()[:16],16))
def style_for(seed,bid):return tuple(STYLES)[int(hashlib.sha256(f'{seed}:{bid}'.encode()).hexdigest()[:8],16)%len(STYLES)]
def smooth(a,b,v):
 t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def patch_size(width,height,ppm=128,max_pixels=1024):
 require(type(width) in (int,float) and type(height) in (int,float) and math.isfinite(width) and math.isfinite(height) and 2<=width<=9.5 and 2<=height<=10.2,'Unsupported bounded facade dimensions')
 require(type(ppm) is int and 96<=ppm<=160 and type(max_pixels) is int and 768<=max_pixels<=1280,'Unsupported map budget')
 ratio=min(ppm,max_pixels/max(width,height));nx=math.ceil(width*ratio-EPS);ny=math.ceil(height*ratio-EPS)
 require(nx<=max_pixels and ny<=max_pixels and min(nx/width,ny/height)>=96,'Insufficient actual metre resolution')
 return nx,ny
EPS=1e-8
def row_edges(height,seed,bid,style):
 r=rng_for(seed,bid,style,'shared-building-course');lo,hi=STYLES[style]['row'];edges=[-.085]
 while edges[-1]<height+.08:edges.append(edges[-1]+float(r.uniform(lo,hi)))
 return np.array(edges,dtype=np.float64)
def xy_warp(x,y,width,height,rng):
 # Continuous bounded edge perturbation; y warp vanishes on both corners, sharing courses across adjacent facades.
 phases=rng.uniform(0,2*np.pi,6)
 envelope=np.sin(np.pi*x/width)
 wx=.0045*np.sin(x*13.19+y*8.39+phases[0])+.0033*np.sin(x*29.4-y*9.78+phases[1])
 wy=envelope*(.0048*np.sin(x*11.61+y*4.13+phases[2])+.0031*np.sin(x*31.77+y*12.18+phases[3]))
 return x+wx*envelope,y+wy
def generate_masonry(width,height,*,seed,bid,side,style=None,lab_only=False,ppm=128,max_pixels=1024):
 require(lab_only is True,'Dormant material data only')
 require(type(seed) is int and 0<=seed<2**32 and isinstance(bid,str) and 0<len(bid)<100 and type(side) is int and 0<=side<=15,'Invalid seed/facade identity')
 style=style or style_for(seed,bid);require(style in STYLES,'Unknown masonry style')
 nx,ny=patch_size(width,height,ppm,max_pixels);dx=width/nx;dy=height/ny
 # Actual metric cell centres shared by all wall panels on this one facade.
 x,y=np.meshgrid((np.arange(nx,dtype=np.float32)+.5)*dx,(np.arange(ny,dtype=np.float32)+.5)*dy)
 config=STYLES[style];r=rng_for(seed,bid,side,style,'field');X,Y=xy_warp(x,y,width,height,r)
 rows=row_edges(height,seed,bid,style);ri=np.searchsorted(rows,Y,side='right')-1
 require(ri.min()>=0 and ri.max()<len(rows)-1,'Uncovered course')
 ids=np.empty((ny,nx),np.int32);face_distance=np.zeros((ny,nx),np.float32);localx=np.zeros((ny,nx),np.float32);localy=np.zeros((ny,nx),np.float32)
 colors=[];reliefs=[];roughness=[];tilts=[];actual_widths=[];actual_heights=[];block_total=0
 for row in range(len(rows)-1):
    rr=rng_for(seed,bid,side,style,'course',row)
    lo,hi=config['width'];edges=[-float(rr.uniform(.06,.39))]
    while edges[-1]<width+.08:edges.append(edges[-1]+float(rr.uniform(lo,hi)))
    edges=np.array(edges);mask=ri==row
    if not mask.any():continue
    xi=np.searchsorted(edges,X[mask],side='right')-1;require(xi.min()>=0 and xi.max()<len(edges)-1,'Uncovered block')
    sx=X[mask]-edges[xi];ex=edges[xi+1]-X[mask];sy=Y[mask]-rows[row];ey=rows[row+1]-Y[mask]
    ax=np.minimum(sx,ex);ay=np.minimum(sy,ey)
    radius=float(rr.uniform(.014,.029))
    # Rounded/chipped irregular corners in physical units; no periodic texture or sampling wrap.
    corner=np.hypot(np.maximum(radius-ax,0),np.maximum(radius-ay,0))
    d=np.minimum(ax,ay);d=np.where((ax<radius)&(ay<radius),radius-corner,d)
    face_distance[mask]=d;localx[mask]=sx/(edges[xi+1]-edges[xi])-.5;localy[mask]=sy/(rows[row+1]-rows[row])-.5
    ids[mask]=block_total+xi
    for i in range(len(edges)-1):
        v=float(rr.uniform(.84,1.15));warm=float(rr.uniform(-.025,.025));base=np.array(config['palette'])*v+np.array([warm,.25*warm,-warm*.35])
        colors.append(base);reliefs.append(float(rr.uniform(*config['relief'])));roughness.append(float(rr.uniform(.71,.87)));tilts.append(rr.uniform(-.0022,.0022,2))
        if edges[i]>=0 and edges[i+1]<=width and rows[row]>=0 and rows[row+1]<=height:
            actual_widths.append(float(edges[i+1]-edges[i]));actual_heights.append(float(rows[row+1]-rows[row]))
    block_total+=len(edges)-1
 require(len(actual_widths)>25,'Too few physically complete stones')
 base=np.array(colors,np.float32)[ids];raised=np.array(reliefs,np.float32)[ids];rough=np.array(roughness,np.float32)[ids];tilt=np.array(tilts,np.float32)[ids]
 phase=r.uniform(0,2*np.pi,8)
 # Non-periodic low amplitude weathering, no baked direct light or shadow.
 fine=.00075*np.sin(x*93.71+y*71.3+phase[0])+.00055*np.sin(x*157.4-y*103.9+phase[1])
 mott=.013*np.sin(x*11.17+y*7.49+phase[2])+.008*np.sin(x*39.71-y*22.37+phase[3])
 chipped=.0018*np.sin(x*67.91+y*22.5+phase[4])
 d=face_distance+chipped
 mask=smooth(.004,.012,d).astype(np.float32)
 edge=smooth(.006,.031,d)
 crown=1-.13*np.minimum(np.abs(localx)*2,1)**2-.09*np.minimum(np.abs(localy)*2,1)**2
 heightmap=(.0017+mask*(raised*edge*crown+tilt[...,0]*localx+tilt[...,1]*localy)+fine).astype(np.float32)
 mortar=np.array(config['mortar'],np.float32)
 albedo=(base*mask[...,None]+mortar[None,None,:]*(1-mask[...,None])+mott[...,None]).astype(np.float32)
 albedo=np.clip(albedo,.08,.70)
 roughmap=np.clip(rough*mask+.94*(1-mask)+mott*.30,.60,.99).astype(np.float32)
 gy,gx=np.gradient(heightmap,dy,dx)
 normal=np.stack((-gx,-gy,np.ones_like(gx)),axis=-1);normal/=np.linalg.norm(normal,axis=-1)[...,None];normal=normal.astype(np.float32)
 require(np.isfinite(albedo).all() and np.isfinite(heightmap).all() and np.isfinite(normal).all() and np.isfinite(roughmap).all(),'Nonfinite PBR field')
 def mean_shift(period):
    shift=int(round(period/dx));require(0<shift<nx,'Invalid repeat probe')
    return {'period_m':period,'meanAlbedoDelta':float(np.mean(np.abs(albedo[:,shift:]-albedo[:,:-shift]))),'heightNearEqual':float(np.mean(np.abs(heightmap[:,shift:]-heightmap[:,:-shift])<.001))}
 checks=[mean_shift(k) for k in (.56,1.18) if k<width*.60]
 require(all(q['meanAlbedoDelta']>.014 and q['heightNearEqual']<.85 for q in checks),'Periodic material candidate')
 stats={'style':style,'shape':[ny,nx],'metres':[width,height],'pixelMetres':[dx,dy],'uniqueBlocks':int(np.unique(ids).size),'completeBlocks':len(actual_widths),'stoneWidthRange_m':[min(actual_widths),max(actual_widths)],'stoneHeightRange_m':[min(actual_heights),max(actual_heights)],'mortarFraction':float(np.mean(mask<.35)),'heightRange_m':[float(heightmap.min()),float(heightmap.max())],'roughnessRange':[float(roughmap.min()),float(roughmap.max())],'normalMaxUnitError':float(np.max(np.abs(np.linalg.norm(normal,axis=-1)-1))),'oldPeriodProbe':checks,'courseEdges_m':rows.tolist()}
 require(.035<stats['mortarFraction']<.28 and stats['normalMaxUnitError']<1e-5 and stats['heightRange_m'][1]<.035,'Unphysical masonry relief or joint fraction')
 return {'albedoLinear':albedo,'normalXYZ':normal,'roughness':roughmap,'heightMeters':heightmap,'stats':stats,'visualHold':True}
def facade_uv_contract(f,p):
    # One actual physical field per entire facade; wall panels share it even across disjoint apertures.
    w=f['width'];h=p['height'];require(w>0 and h>0,'Invalid facade size')
    def uv(x,y):return x/w,y/h
    points={};checks=continuity=0;area=0.
    for q in f['wall_panels']+f['preexisting_openings']:
        x0,y0,x1,y1=(q[k] for k in ('x0','y0','x1','y1'))
        require(0-EPS<=x0<x1<=w+EPS and 0-EPS<=y0<y1<=h+EPS,'Sourced panel/door beyond actual facade')
        corners=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for a,b in zip(corners,corners[1:]+corners[:1]):
            u,v=uv(*a),uv(*b);physical=math.dist(a,b);recon=math.hypot((v[0]-u[0])*w,(v[1]-u[1])*h)
            require(abs(recon-physical)<1e-7,'Metric facade UV derivative changed');checks+=1
            if a in points:require(points[a]==u,'Adjacent panel UV changed');continuity+=1
            points[a]=u
        area+=(x1-x0)*(y1-y0)
    require(abs(area-w*h)<1e-5,'Structural apertures or wall area changed')
    return {'metricEdgeChecks':checks,'sharedPhaseChecks':continuity,'area_m2':area}
def array_digest(out):
    h=hashlib.sha256()
    for k in ('albedoLinear','normalXYZ','roughness','heightMeters'):
        h.update(k.encode());h.update(out[k].tobytes(order='C'))
    return h.hexdigest()
def encode_maps(out,*,lab_only=False):
    """Original in-memory texture byte data for future importer; no raster file writing."""
    require(lab_only is True and out.get('visualHold') is True,'Dormant texture encoding only')
    a=out['albedoLinear'];n=out['normalXYZ'];r=out['roughness']
    # Exact sRGB transfer for color only. Normal and roughness remain linear data.
    srgb=np.where(a<=.0031308,a*12.92,1.055*np.power(a,1/2.4)-.055)
    rgb=lambda x:np.rint(np.clip(x,0,1)*255).astype(np.uint8)
    maps={'albedoSRGB8':rgb(srgb),'normalLinear8':rgb(n*.5+.5),'roughnessLinear8':rgb(r)}
    require(maps['albedoSRGB8'].shape==maps['normalLinear8'].shape and maps['roughnessLinear8'].shape==maps['albedoSRGB8'].shape[:2],'Incoherent map dimensions')
    return maps
def active_memory_plan(patches,*,budget_mib=48):
    """Bounded visible patch budget; does not choose unknown actual visibility."""
    require(type(budget_mib) in (int,float) and 8<=budget_mib<=128 and isinstance(patches,(tuple,list)) and len(patches)<=12,'Invalid active material budget')
    # Conservative RGBA8 allocation for all three textures, not optimistic RGB/R8 GPU layout.
    raw=0;pixels=0
    for shape in patches:
        require(len(shape)==2 and all(type(v) is int and 1<=v<=1280 for v in shape),'Invalid map shape')
        y,x=shape;pixels+=x*y
        # Explicit full mip chain accounting.
        while True:
            raw+=x*y*12
            if x==1 and y==1:break
            x=max(1,x//2);y=max(1,y//2)
    return {'activePatches':len(patches),'pixels':pixels,'bytesRGBA8FullMipChain':raw,'MiB':raw/(1024**2),'budgetMiB':budget_mib,'status':'PASS_DATA_MEMORY' if raw<=budget_mib*1024**2 else 'HOLD_MEMORY','visualHold':True}
