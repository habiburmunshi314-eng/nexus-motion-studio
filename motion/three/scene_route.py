"""Explicit lab-only routing; never replace an unsupported story with random visuals."""
def interior_eligible(q):
    return (q.get('scene')=='room' and q.get('location')=='room' and q.get('interior_kind') in ('kitchen','gallery','hall') and q.get('coastal_interior') is True and q.get('light')=='day' and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and isinstance(q.get('frames'),int) and q['frames']>0)
def planet_eligible(q):
    return (q.get('scene')=='space' and q.get('location')=='space' and q.get('fictional_space') is True and q.get('space_preset') in ('terran','ringed','sun','orbit') and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and isinstance(q.get('frames'),int) and q['frames']>0)
def dune_eligible(q):
    return (q.get('scene')=='desert' and q.get('location')=='desert' and q.get('dune_illustration') is True and q.get('light')=='twilight' and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and 0<=q['layout']<=0xffffffff and isinstance(q.get('frames'),int) and 1<=q['frames']<=180)
def city_eligible(q):
    return (q.get('scene')=='city' and q.get('location')=='city' and q.get('quiet_city') is True and q.get('light')=='twilight' and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and 0<=q['layout']<=0xffffffff and isinstance(q.get('frames'),int) and 1<=q['frames']<=120)
def crowd_eligible(q):
    return (q.get('scene')=='walk' and q.get('crowd_terrain_explicit') is True and q.get('location') in ('forest','mountain') and q.get('light') in ('day','twilight') and not q.get('wet') and not q.get('parked') and isinstance(q.get('crowd_count'),int) and 2<=q['crowd_count']<=32 and isinstance(q.get('layout'),int) and isinstance(q.get('frames'),int) and 1<=q['frames']<=150 and (q.get('actor_profile') is None or adult(q)))
def outdoor_eligible(q):
    return (q.get('scene') in ('walk','forest','mountain','road') and q.get('location') in ('forest','mountain') and q.get('light') in ('day','twilight') and not q.get('wet') and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and isinstance(q.get('frames'),int) and q['frames']>0 and (q['scene']!='walk' or bool((q.get('actor_profile') or {}).get('id'))))
def adult(q):
    a=q.get('actor_profile')
    return bool(a and a.get('age',0)>=18 and a.get('wardrobe')=='modern_neutral')
def resolve_route(q,backend):
    if backend=='dune' and dune_eligible(q):return 'dune'
    if backend=='city' and city_eligible(q):return 'city'
    if backend=='crowd' and crowd_eligible(q):return 'crowd'
    if backend=='planet' and planet_eligible(q):return 'planet'
    if backend=='interior' and interior_eligible(q):return 'interior'
    if backend=='grounded' and outdoor_eligible(q) and adult(q):return 'grounded'
    if backend=='procedural' and outdoor_eligible(q):return 'procedural'
    if backend=='mixed':
        if dune_eligible(q):return 'dune'
        if city_eligible(q):return 'city'
        if interior_eligible(q):return 'interior'
        if planet_eligible(q):return 'planet'
        if crowd_eligible(q):return 'crowd'
        if outdoor_eligible(q):
            if adult(q):return 'grounded'
            if q.get('actor_profile') is None:return 'procedural'
    raise ValueError('Unsupported lab shot: '+str(q.get('scene'))+'/'+str(q.get('location')))

def route_world_key(q):
    return (q.get('layout'),q.get('location'),q.get('light'),(q.get('actor_profile') or {}).get('id'),q.get('scene')=='walk' and not q.get('parked'),q.get('space_preset'),q.get('crowd_count',0))
def crowd_world_id(q):
    if not crowd_eligible(q):raise ValueError('Unsupported crowd world')
    return '-'.join(map(str,(q['layout'],q['location'],q['light'],q['crowd_count'],(q.get('actor_profile') or {}).get('id','none'))))
def validate_plan_routes(plan,backend):
    routes=[resolve_route(q,backend) for q in plan]
    totals={}
    for q,r in zip(plan,routes):
        if r in ('crowd','city','dune'):
            k=(r,crowd_world_id(q) if r=='crowd' else route_world_key(q));totals[k]=totals.get(k,0)+q['frames']
            limit={'crowd':150,'city':120,'dune':180}[r]
            if totals[k]>limit:raise ValueError(f'{r} route supports at most {limit} continuous world frames')
    return routes
