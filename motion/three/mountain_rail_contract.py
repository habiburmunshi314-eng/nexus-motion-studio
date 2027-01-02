"""Native camera evidence for bounded actor-free scenic mountain shots."""
import math
def num(x):return type(x) in (int,float) and math.isfinite(x)
def vector(v):return isinstance(v,list) and len(v)==3 and all(num(x) for x in v)
def verify_rail(q,rail,scenic):
    if not isinstance(rail,dict) or not isinstance(scenic,dict):raise ValueError('Missing scenic aerial evidence')
    h=rail.get('railPathHash');n=rail.get('railFrames');step=rail.get('railMaxStep');clear=rail.get('railMinTerrainClearance');travel=rail.get('railTravel');p=rail.get('railGroundProbes');e=rail.get('railGroundError')
    if (rail.get('railStyle')!=q['camera'] or type(n) is not int or n!=q['frames'] or not isinstance(h,str) or len(h)!=8 or any(c not in '0123456789abcdef' for c in h) or not num(step) or not 0<=step<=7.05/30 or not num(clear) or not 24<=clear<=40 or not num(travel) or not 0<=travel<=min(40,(n-1)/30*7.01) or type(p) is not int or not 1<=p<=min(n,13) or not num(e) or not 0<=e<=.00015):raise ValueError('Invalid scenic aerial rail')
    lod=scenic.get('tevyLODs');trees=scenic.get('tevyTrees');ferns=scenic.get('tevyFerns');anchor=scenic.get('tevyAnchorError');tri=scenic.get('tevyTriangles')
    if (type(trees) is not int or trees<100 or type(ferns) is not int or ferns<25 or not isinstance(lod,list) or len(lod)!=3 or any(type(x) is not int or x<1 for x in lod) or sum(lod)!=trees or not num(anchor) or not 0<=anchor<=.026 or type(tri) is not int or not 0<tri<8_000_000 or scenic.get('tevySpecies')!=['european-beech','scots-pine','silver-birch']):raise ValueError('Invalid scenic textured trees')
    return (h,n,q['camera'],trees,tuple(lod),ferns,tri)
def rail_row(row,frame):
    if not isinstance(row,dict) or row.get('frame')!=frame or not vector(row.get('eye')) or not vector(row.get('target')) or not num(row.get('clearance')) or not 24<=row['clearance']<=40:raise ValueError('Invalid actual rail frame')
    x,y,z=row['eye']
    if not -22<=x<=22 or not 28<=y<=35 or not -13<=z<=20 or row['target'][2]!=-230:raise ValueError('Camera left scenic rail bounds')
    return row
def rail_step(a,b):
    if b['frame']!=a['frame']+1 or math.dist(a['eye'],b['eye'])>7.05/30+.0001:raise ValueError('Rail clock or cross-shard camera speed mismatch')
