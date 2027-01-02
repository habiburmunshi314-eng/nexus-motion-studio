"""Optional historical street detail planning. Explicit script permission only, no rendering."""
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

def plan_props(plan,facade,allowed=()):
    if not isinstance(allowed,(tuple,list)) or any(a not in ('awning','planter') for a in allowed):raise ValueError('Unknown script prop permission')
    if not allowed:return []
    if plan.get('era')!='medieval_europe' or facade.get('seed')!=plan.get('seed'):raise ValueError('Historical data mismatch')
    blocked=unary_union([LineString(r['points']).buffer(r['width']/2) for r in plan['roads']]+[Polygon(plan['plaza'])])
    buildings={p['id']:Polygon(p['footprint']) for p in plan['plots']}
    occupied=[];out=[]
    def check(poly,bid):
        return poly.is_valid and poly.area>0 and poly.distance(blocked)>=.35-1e-7 and all(poly.distance(v)>=.08 for k,v in buildings.items() if k!=bid) and all(poly.distance(v)>=.08 for v in occupied)
    for b in facade['buildings']:
        f=b['facades'][b['frontage_index']];d=next(o for o in f['preexisting_openings'] if o['kind']=='door');a=f['a'];u=[(f['b'][i]-a[i])/f['width'] for i in (0,1)];n=f['normal']
        def p(x,y):return [a[i]+u[i]*x+n[i]*y for i in (0,1)]
        def opening_hits(x0,x1,y0,y1):
            return any(min(x1,o['x1'])-max(x0,o['x0'])>1e-7 and min(y1,o['y1'])-max(y0,o['y0'])>1e-7 for o in f['preexisting_openings'])
        if 'awning' in allowed:
            x0=d['x0']-.22;x1=d['x1']+.22;y0=d['y1']+.16;y1=y0+.25
            if x0>=.08 and x1<=f['width']-.08 and y0>=2.35 and not opening_hits(x0,x1,y0,y1):
                poly=Polygon([p(x0,.02),p(x1,.02),p(x1,.55),p(x0,.55)])
                if check(poly,b['id']):
                    occupied.append(poly);out.append({'role':'awning','building':b['id'],'xz':list(poly.exterior.coords)[:-1],'dimensions_m':[x1-x0,.53,.25],'bottom_y_m':y0,'min_road_clearance_m':poly.distance(blocked)})
        if 'planter' in allowed:
            for x in (.42,f['width']-.42):
                x0=x-.24;x1=x+.24
                if x0<.08 or x1>f['width']-.08 or (x0<d['x1']+.28 and x1>d['x0']-.28):continue
                poly=Polygon([p(x0,.16),p(x1,.16),p(x1,.62),p(x0,.62)])
                if check(poly,b['id']) and not opening_hits(x0,x1,0,.48):
                    occupied.append(poly);out.append({'role':'planter','building':b['id'],'xz':list(poly.exterior.coords)[:-1],'dimensions_m':[.48,.46,.48],'bottom_y_m':0.,'min_road_clearance_m':poly.distance(blocked)});break
    return out
