"""Fail-closed evidence for the bounded dry civilian road vehicle route."""
import hashlib,json,math
PIN='337f2f348ffccd008956ba8f200e70c9c92c542d'
ASSET_SHA='0f8b30a486b6885db3a75877b82201471c5306be255e1a7484456ccc5165293b'
ASSET_SHAS=frozenset((ASSET_SHA,'92d5e1b8768f5c36b2d72daf867ca59656b71b9cce8e8b1aedf6f8c5ec877a7e'))
def num(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def vector(v,n):return isinstance(v,list) and len(v)==n and all(num(x) for x in v)
def digest(v):return isinstance(v,str) and len(v)==64 and all(c in '0123456789abcdef' for c in v)
def pose(s):
    if not isinstance(s,dict) or not isinstance(s.get('frame'),int) or not 0<=s['frame']<=150 or s.get('contacts')!=4 or not vector(s.get('position'),3) or not vector(s.get('quaternion'),4) or not num(s.get('speed')) or not 0<=s['speed']<=5 or not isinstance(s.get('wheels'),list) or len(s['wheels'])!=4:raise ValueError('Invalid physical vehicle pose')
    p=s['position']
    if not -.1<=p[0]<=15 or not .45<=p[1]<=.9 or abs(p[2])>.1:raise ValueError('Vehicle left verified central lane')
    values=[s['frame'],*p,*s['quaternion'],s['speed']]
    for w in s['wheels']:
        if w.get('contact') is not True or not vector(w.get('position'),3) or not vector(w.get('quaternion'),4) or any(not num(w.get(k)) for k in ('rotation','steering','suspension','terrainGap')) or abs(w['terrainGap'])>.025 or not .08<=w['suspension']<=.35 or abs(w['steering'])>.001:raise ValueError('Invalid physical tire pose')
        values.extend([*w['position'],*w['quaternion'],w['rotation'],w['steering'],w['suspension'],w['terrainGap']])
    return hashlib.sha256(json.dumps([round(v*10**6) for v in values],separators=(',',':')).encode()).hexdigest()
def verify_meta(meta):
    if meta.get('vehicleSha') not in ASSET_SHAS or meta.get('vehicleSource')!=PIN or meta.get('roadProbes')!=25 or not vector(meta.get('continuationProbes'),10) or any(not .04<=v<=.05 for v in meta['continuationProbes']):raise ValueError('Missing validated road/civilian asset evidence')
def render_row(q,frame,res,meta):
    verify_meta(meta)
    if res.get('frame')!=frame or res.get('seed')!=q['layout'] or res.get('sha')!=meta['vehicleSha'] or res.get('world')!=meta['world'] or res.get('roadProbes')!=25 or res.get('continuationProbes')!=meta['continuationProbes'] or res.get('contacts')!=4 or not vector(res.get('position'),3) or res.get('triangles',0)<1000:raise ValueError('Road vehicle clock/identity mismatch')
    s=res.get('physical');p=pose(s)
    if s['frame']!=frame or abs(res['speed']-s['speed'])>1e-7 or max(abs(a-b) for a,b in zip(res['position'],[-2.05+s['position'][2],s['position'][1],9-s['position'][0]]))>.0001:raise ValueError('Rendered chassis diverged from physical state')
    wheels=res.get('wheels')
    if not isinstance(wheels,list) or len(wheels)!=4:raise ValueError('Missing rendered tires')
    gaps=[]
    for i,w in enumerate(wheels):
        if w.get('id')!=i or w.get('contact') is not True or not num(w.get('minGap')) or abs(w['minGap'])>.035 or w.get('samples',0)<16 or not num(w.get('rotation')) or abs(w['rotation']-s['wheels'][i]['rotation'])>1e-7:raise ValueError('Rendered tire ground mismatch')
        gaps.append(w['minGap'])
    return {'frame':frame,'position':res['position'],'speed':res['speed'],'contacts':4,'tire_gaps':gaps,'rotations':[w['rotation'] for w in wheels],'pose':p}
def validate_row(row,frame):
    if row.get('frame')!=frame or not vector(row.get('position'),3) or not num(row.get('speed')) or not 0<=row['speed']<=5 or row.get('contacts')!=4 or not vector(row.get('tire_gaps'),4) or any(abs(g)>.035 for g in row['tire_gaps']) or not vector(row.get('rotations'),4) or not digest(row.get('pose')):raise ValueError('Invalid road vehicle shard frame')
    x,y,z=row['position']
    if abs(x+2.05)>.1 or not .45<=y<=.9 or not -6<=z<=9.1:raise ValueError('Vehicle exceeds bounded road')
