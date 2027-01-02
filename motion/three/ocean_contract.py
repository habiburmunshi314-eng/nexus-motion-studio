"""Bounded illustrative coastal exterior. Checks wave-following pose and actual
rendered water support error. Not a buoyancy certification or thrust simulation."""
import math,json,hashlib
SHA='9c0f582916f85eeca4995e682bb6ef66a58bea8e98af27e401c5881a99ba1c30'
def numeric(v):return isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v)
def vector(v,n):return isinstance(v,list) and len(v)==n and all(numeric(x) for x in v)
def pose(r):
    if not isinstance(r.get('frame'),int) or not 0<=r['frame']<=150 or not numeric(r.get('z')) or abs(r['z']-r['frame']/30*1.6)>1e-7 or not all(numeric(r.get(k)) for k in ('bodyY','target','heaveError')) or not vector(r.get('normal'),3) or not vector(r.get('support'),4):raise ValueError('Invalid ocean wave-follow clock')
    n=r['normal']
    if abs(math.sqrt(sum(x*x for x in n))-1)>1e-6 or n[1]<.90 or r['heaveError']>.4 or abs(r['heaveError']-abs(r['bodyY']-r['target']))>1e-7 or abs(r['target']-sum(r['support'])/4)>1e-7:raise ValueError('Unverified ocean support attitude')
    return hashlib.sha256(json.dumps([round(v*10**6) for v in [r['frame'],r['z'],r['bodyY'],r['target'],r['heaveError'],*n,*r['support']]],separators=(',',':')).encode()).hexdigest()
def verify_meta(meta):
    if meta.get('boatSha')!=SHA or meta.get('wave_count')!=12 or meta.get('significantHeight')!=1.3 or not isinstance(meta.get('vertices'),int) or meta['vertices']<10000:raise ValueError('Missing audited ocean asset/spectrum')
def render_row(q,f,res,meta):
    verify_meta(meta);r=res.get('physical',{});sig=pose(r)
    if r['frame']!=f or res.get('frame')!=f or res.get('sha')!=SHA or res.get('seed')!=q['layout'] or res.get('world')!=meta['world'] or not vector(res.get('meshErrors'),4) or any(not 0<=x<=.12 for x in res['meshErrors']) or not numeric(res.get('heave')) or abs(res['heave']-r['bodyY'])>1e-7 or res.get('vertices')!=meta['vertices']:raise ValueError('Actual rendered ocean support differs')
    return {'frame':f,'z':r['z'],'heave':r['bodyY'],'heaveError':r['heaveError'],'normal':r['normal'],'support':r['support'],'meshErrors':res['meshErrors'],'pose':sig}
def verify_row(r,f):
    if r.get('frame')!=f or not numeric(r.get('z')) or abs(r['z']-f/30*1.6)>1e-7 or not all(numeric(r.get(k)) for k in ('heave','heaveError')) or not 0<=r['heaveError']<=.4 or not vector(r.get('normal'),3) or abs(math.sqrt(sum(x*x for x in r['normal']))-1)>1e-6 or r['normal'][1]<.90 or not vector(r.get('support'),4) or not vector(r.get('meshErrors'),4) or any(not 0<=x<=.12 for x in r['meshErrors']) or not isinstance(r.get('pose'),str) or len(r['pose'])!=64 or any(c not in '0123456789abcdef' for c in r['pose']):raise ValueError('Invalid ocean shard evidence')
