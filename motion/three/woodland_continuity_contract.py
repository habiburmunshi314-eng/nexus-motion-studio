"""Opt-in scenic layer evidence independent from actor/physics route.
No automatic activation here; caller must add strict scene-specific gating.
"""
import math,re
VERSION='woodland-side-depth-v1'
TRI={'grey-alder:1':7770,'grey-alder:2':1980,'rowan:2':2064,'hazel-shrub:1':2554,'hazel-shrub:2':1070,'heather-clump:1':1936,'heather-clump:2':88}
def finite(v,a,b):return type(v) in (int,float) and math.isfinite(v) and a<=v<=b
def verify_woodland_continuity(seed,m):
 if type(seed) is not int or not 0<=seed<=0xffffffff or m.get('seed')!=seed or m.get('version')!=VERSION or m.get('sourceCount')!=7 or m.get('noCastShadow') is not True or m.get('ridgeVertices')!=4163 or m.get('ridgeTriangles')!=7920:raise ValueError('Missing exact woodland continuity evidence')
 count=m.get('actualRoots');types=m.get('types');existing=m.get('existingRoots');far=m.get('farRoots');deep=m.get('deepTrailRoots')
 if type(count) is not int or not isinstance(types,dict) or set(types)!=set(TRI) or any(type(v) is not int or not 1<=v<=100 for v in types.values()) or sum(types.values())!=count or m.get('groundRayCount')!=count or type(existing) is not int or type(far) is not int or existing+far!=count or not 100<=existing<=175 or not 25<=far<=35 or type(deep) is not int or not 15<=deep<=27 or m.get('botanicalTriangles')!=sum(types[k]*TRI[k] for k in TRI):raise ValueError('Invalid actual botanical and anchor evidence')
 if not finite(m.get('rootError'),0,.001) or not finite(m.get('minLowLaneClear'),.54,6) or not finite(m.get('minOriginExtentClear'),6.49,20) or not finite(m.get('minLaneExtentClear'),-6,6):raise ValueError('Woodland physical lane or root evidence failed')
 if not re.fullmatch('[a-f0-9]{8}',m.get('originalTerrainBefore','')) or m.get('originalTerrainBefore')!=m.get('originalTerrainAfter') or not re.fullmatch('[a-f0-9]{8}',m.get('layoutHash','')):raise ValueError('Original contact terrain or layout changed')
 return (seed,count,tuple(sorted(types.items())),m['layoutHash'],m['originalTerrainBefore'],m['minLowLaneClear'])
