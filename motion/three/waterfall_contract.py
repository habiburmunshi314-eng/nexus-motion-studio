"""Bounded generic waterfall: actual timed ballistic particles; no CFD claim."""
import math,hashlib,json
ROCK_PINS=['2e7d3905a272ac7a83b0011e8d453909a6a69bb020bfa99ea1e203c9f7d549df','018b06ff3c50f5bfca8619bd6807d20a35186fea8e02b18e85d0564932beade6','6e99d48bd19758e3bc7d008165fa14804da6c7a2a5f654f42a5b277198873c3a']
MODEL_PINS=['9b6b04bd8c42f94abb5f6553106642eec808439ae2309846583b915c9b1c8d90','56a64a57948d13d22ed859bcee0ce5e284159a069942d2ea0e3f0d2169a41a8b','20be1b2801f72cebeb3d5b91a5b275e7645de54d160771e881ea9061b8e726c3','f52e44fc1de7bcd31c1eb6a2cdcd509e5fae18d7ab2162f89d1bdbe17eac5f00']
def num(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def valid(v,a,b):return num(v) and a<=v<=b
def verify_meta(m):
    if m.get('rockPins')!=ROCK_PINS or m.get('modelPins')!=MODEL_PINS:raise ValueError('Missing exact waterfall assets')
    t=m.get('treeMetrics',{});c=m.get('rockEvidence',{})
    if not isinstance(t.get('count'),int) or not 90<=t['count']<=520 or not isinstance(t.get('triangles'),int) or not 0<t['triangles']<=4_000_000 or not valid(t.get('maxRootError'),0,.026) or not isinstance(t.get('lods'),list) or len(t['lods'])!=2 or any(not isinstance(v,int) or v<=0 for v in t['lods']) or sum(t['lods'])!=t['count']:raise ValueError('Invalid waterfall tree placement')
    if c.get('cliffTriangles')!=27360 or c.get('cliffVertices')!=13937 or not valid(c.get('cliffCorridor'),.2,10):raise ValueError('Missing continuous cliff evidence')
    if m.get('fallGroundProbes')!=135 or not valid(m.get('fallGroundClearance'),-.06,30) or not valid(m.get('rimGap'),-.12,1) or not valid(m.get('poolDepth'),.35,10) or not isinstance(m.get('frontProbes'),int) or not 100<=m['frontProbes']<=135 or not valid(m.get('minFrontGap'),.05,30):raise ValueError('Unsupported waterfall contact or clearance')
    h=m.get('fallH');T=m.get('fallTime')
    if not valid(h,17.6,19.2) or not valid(T,1,3) or abs(T-math.sqrt(2*h/9.81))>1e-8 or not num(m.get('footZ')) or abs(m['footZ']-(-3.9+3.3*T))>1e-7:raise ValueError('Waterfall time/height mismatch')
    return (tuple(MODEL_PINS),tuple(ROCK_PINS),round(h*1e6),t['count'],tuple(t['lods']),t['triangles'],m['frontProbes'],round(m['minFrontGap']*1e6))
def pose(r,h):
    if not isinstance(r.get('frame'),int) or not 0<=r['frame']<=150 or not valid(r.get('minY'),.019999,h+.020001) or not valid(r.get('maxY'),r['minY'],h+.020001) or not valid(r.get('maxError'),0,1e-7) or not valid(r.get('maxGeometryError'),0,2e-6) or not valid(r.get('minSplashY'),.019999,1.02) or not valid(r.get('maxSplashY'),r['minSplashY'],1.02) or not valid(r.get('splashError'),0,2e-6):raise ValueError('Invalid waterfall particle tick')
    if not num(r.get('fallTime')) or abs(r['fallTime']-math.sqrt(2*h/9.81))>1e-8 or not num(r.get('impact')) or abs(r['impact']-.02)>1e-7 or not num(r.get('impactSpeed')) or abs(r['impactSpeed']-math.sqrt(2*9.81*h))>1e-7:raise ValueError('Bad waterfall gravity impact')
    s=r.get('samples')
    if not isinstance(s,list) or len(s)!=18 or not all(num(v) for v in s) or any(not .019999<=s[i]<=h+.020001 for i in (1,4,7,10)) or any(not .019999<=s[i]<=1.02 for i in (13,16)):raise ValueError('Invalid actual waterfall particle samples')
    return hashlib.sha256(json.dumps([round(x*10**6) for x in [r['frame'],r['minY'],r['maxY'],r['minSplashY'],r['maxSplashY'],*s]],separators=(',',':')).encode()).hexdigest()
def render_row(q,f,res,meta):
    verify_meta(meta)
    r=res.get('evidence',{});sig=pose(r,meta['fallH'])
    if res.get('frame')!=f or r['frame']!=f or res.get('seed')!=q['layout'] or res.get('world')!=meta['world'] or res.get('treeMetrics')!=meta['treeMetrics'] or res.get('rockEvidence')!=meta['rockEvidence'] or res.get('modelPins')!=MODEL_PINS or not num(res.get('triangles')) or res['triangles']<100000:raise ValueError('Rendered waterfall metadata differs')
    return {**r,'pose':sig}
def verify_row(r,f,h):
    if r.get('frame')!=f or pose(r,h)!=r.get('pose'):raise ValueError('Invalid rendered waterfall tick or digest')
