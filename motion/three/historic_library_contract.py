"""Strict fictional actor-free historic stone library interior, not a named site."""
import math,re
VERSION='fictional-historic-library-v1'
EN=r'(?:an? )?(?:fictional|illustrative) (?:empty )?(?:old |historic )?stone library (?:reading )?hall in daylight[.!]?'
HI=r'kalpanik (?:khaali )?(?:purana )?patthar ka pustakalaya din mein[.!]?'
def requested(text):
    return isinstance(text,str) and bool(re.fullmatch(r'(?:'+EN+'|'+HI+')',text.strip(),re.I)) and len(text.split())<=10

def eligible(q):
    try:
        from .scene_registry import PRIMARY_ROUTE_FLAGS
    except ImportError:  # Direct quality_render.py and join_quality_shards.py entrypoints.
        from scene_registry import PRIMARY_ROUTE_FLAGS
    others=PRIMARY_ROUTE_FLAGS-{'library_version','library_fictional'}
    return bool(requested(q.get('text')) and q.get('scene')=='card' and q.get('location')=='card' and q.get('light')=='day' and q.get('actor_profile') is None and q.get('crowd_count')==0 and q.get('wet') is False and q.get('parked') is False and q.get('action')=='default' and q.get('camera') in ('push','arc','pull') and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=151 and not any(q.get(k) is not None for k in others|{'alpine_version','alpine_fictional','rain_route','rbc_route','bicycle_route','quiet_city','historical_town','fictional_space','coastal_interior','dune_illustration'}))

def select_library(shots):
    for q in shots:
        if eligible(q):q.update(library_version=VERSION,library_fictional=True)
        elif requested(q.get('text')):raise ValueError('Unsupported fictional library context')
    return shots

COUNTS={'sourceFiles':23,'fortTextureFiles':9,'sourceShelves':40,'realBookSets':12,'sourceBookVolumes':240,'sourceTables':4,'sourceDoor':1,'archStones':150,'placements':45}
TRI={'wooden_bookshelf_worn':10106,'book_encyclopedia_set_01':67306,'small_wooden_table_01':3410,'large_castle_door':12640}
SUPPORT=(.3918779209099348,.6715468481027385,.9604533031428487,1.276523407532809,1.6633825860760294)
CAMERAS=(
 ((-.60,1.72,3.25),(-.1,1.82,1.7),(-.6,2.45,-8.8),(0,2.55,-9.7)),
 ((-1.4,1.52,-.5),(-.7,1.68,-2.1),(-2.8,1.68,-5.8),(-1.9,2,-7.1)),
 ((1.4,2.2,-3.5),(.7,2.05,-5.1),(0,2.8,-12.5),(0,2.8,-15.1)),
)
def _near(xs,ys):
    return isinstance(xs,(list,tuple)) and len(xs)==len(ys) and all(type(x) in (int,float) and math.isfinite(x) and abs(x-y)<=1e-6 for x,y in zip(xs,ys))

def verify_library(q,report):
    if not eligible(q) or q.get('library_version')!=VERSION or q.get('library_fictional') is not True:raise ValueError('Unverified library route')
    m=report.get('meta',{})
    if report.get('actor') is not None or m.get('version')!=VERSION or m.get('seed')!=q['layout'] or m.get('sourceTriangles')!=TRI or any(m.get(k)!=v for k,v in COUNTS.items()) or not _near(m.get('shelfSupport'),SUPPORT):raise ValueError('Library source/geometry changed')
    p=m.get('proceduralBookVolumes')
    if type(p) is not int or not 2600<=p<=4100:raise ValueError('Library distant book geometry invalid')
    t=m.get('tableSupport')
    if not isinstance(t,dict) or t.get('legs')!=4 or t.get('connections')!=6 or type(t.get('maxGroundError')) not in (int,float) or not 0<=t['maxGroundError']<=1e-6:raise ValueError('Library table must have four grounded legs and six physical connections')
    return (q['layout'],p,*m['shelfSupport'],t['legs'],t['connections'],t['maxGroundError'])

def verify_frame(q,i,res):
    if type(i) is not int or not 0<=i<q['frames'] or res.get('library_version')!=VERSION or res.get('library_seed')!=q['layout'] or res.get('library_frame')!=i or res.get('actor') is not None:raise ValueError('Invalid native library frame')
    v={'push':0,'arc':1,'pull':2}[q['camera']]
    p=i/max(1,q['frames']-1)
    if v==2:p=1-p
    u=p*p*(3-2*p);a,b,ta,tb=CAMERAS[v]
    eye=tuple(x+(y-x)*u for x,y in zip(a,b));target=tuple(x+(y-x)*u for x,y in zip(ta,tb))
    tris=res.get('triangles')
    if not _near(res.get('view'),eye) or not _near(res.get('target'),target) or type(tris) is not int or not 1000000<=tris<=2200000:raise ValueError('Invalid bounded library camera or mesh count')
    return {'frame':i,'eye':eye,'target':target,'triangles':tris}

def replay_frame(q,i,row):
    if not isinstance(row,dict):raise ValueError('Missing library frame evidence')
    return verify_frame(q,i,dict(actor=None,library_version=q['library_version'],library_seed=q['layout'],library_frame=row.get('frame'),view=row.get('eye'),target=row.get('target'),triangles=row.get('triangles')))
