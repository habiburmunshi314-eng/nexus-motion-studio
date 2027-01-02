"""Independent terrain mesh/contact/volume and ash envelope evidence."""
import re,math,json
try:
 from .volcano_selector import eligible,ROUTE
except ImportError:
 from volcano_selector import eligible,ROUTE
PINS={'rocky_terrain_Diffuse.jpg':'429315865fd89c150272592f6d93def174c6f69804a565ff08e53627a885579b','rocky_terrain_nor_gl.jpg':'a6556e1220c6e6c822e68ceeb9589719e4db8c87340199657cc705fea6ecf391','rocky_terrain_Rough.jpg':'b37dfff29fff10a219bfe73886940625df63b345289ea6b71ec5f6ddadc8adcb'}
def num(v,a,b=None):return type(v) in (int,float) and math.isfinite(v) and v>=a and (b is None or v<=b)
def sha(x):return isinstance(x,str) and re.fullmatch(r'[a-f0-9]{64}',x) is not None
def verify_meta(q,m):
 if not eligible(q) or m.get('world')!=json.dumps([ROUTE,q['layout']],separators=(',',':')) or m.get('seed')!=q['layout'] or m.get('actor') is not None or m.get('grid')!=[301,301] or m.get('cell')!=10 or m.get('terrainTriangles')!=180000 or m.get('distantTriangles')!=37152 or m.get('stitchTriangles')!=2400 or not num(m.get('seamError'),0,.002) or not sha(m.get('terrainDigest')) or not num(m.get('peak'),850,1400) or not num(m.get('channelRise'),-4,-.45) or m.get('groundProbes')!=62 or not num(m.get('groundError'),0,.001) or not num(m.get('rockInstances'),250,480) or not num(m.get('maxRockFloating'),-100,0) or m.get('timeScale')!=6 or m.get('model')!='fictional-natural-reduced-order' or m.get('texturePins')!=PINS or m.get('label')!='fictional-time-accelerated':raise ValueError('Volcano terrain, exact texture/license or presentation metadata mismatch')
 return m
def verify_state(q,f,r):
 if type(f) is not int or not 0<=f<=180 or r.get('n')!=f or r.get('tick')!=4*f or not num(r.get('physicalSeconds'),0,36.001) or abs(r['physicalSeconds']-f/5)>1e-7 or not sha(r.get('pose')) or r.get('massError')!=0 or r.get('initialMass')!=12320 or not num(r.get('emitted'),0,20000) or r.get('mass')!=r['initialMass']+r['emitted'] or type(r.get('parcels')) is not int or r['mass']!=140*r['parcels'] or not num(r.get('travel'),0,30000) or not num(r.get('maxLavaSpeed'),0,7) or not num(r.get('front'),708,1000) or not num(r.get('minSlope'),.15,2) or not num(r.get('minPuffGap'),.01,1000) or not num(r.get('maxPlumeHeight'),1000,3000) or not num(r.get('ashCount'),10,80) or not num(r.get('ventY'),700,900):raise ValueError('Volcano deterministic downhill mass, ash or time state failed')
 return r
def verify_boundary(q,f,r):return verify_state(q,f,r)['pose']
def render_row(q,f,r,m):
 verify_meta(q,m);verify_state(q,f,r)
 if r.get('frame')!=f or r.get('seed')!=q['layout'] or r.get('actor') is not None or r.get('lavaVertices')!=1980 or r.get('lavaTriangles')!=3504 or not num(r.get('actualGap'),.10,2) or not num(r.get('centroidGap'),.08,2) or not num(r.get('sideContactError'),0,.001) or not num(r.get('rayError'),0,.001) or not num(r.get('maxThickness'),.80,1) or not num(r.get('minVisualGap'),.01,1600) or not num(r.get('cameraClearance'),100,5000) or not num(r.get('triangles'),180000):raise ValueError('Volcano actual rendered terrain/lava/ash geometry or camera contact failure')
 return {k:r[k] for k in ('n','tick','physicalSeconds','mass','massError','initialMass','emitted','travel','maxLavaSpeed','front','minSlope','minPuffGap','maxPlumeHeight','ashCount','parcels','ventY','pose','actualGap','centroidGap','sideContactError','rayError','maxThickness','minVisualGap','cameraClearance')}
def step(a,b):
 if b['n']!=a['n']+1 or b['tick']!=a['tick']+4 or any(b[k]+1e-8<a[k] for k in ('mass','emitted','travel','maxLavaSpeed','front','maxPlumeHeight')) or any(b[k]>a[k]+1e-8 for k in ('minSlope','minPuffGap')) or not 0<b['front']-a['front']<7*6/30+.01:raise ValueError('Volcano timeline or downhill front continuity failed')
 return True
