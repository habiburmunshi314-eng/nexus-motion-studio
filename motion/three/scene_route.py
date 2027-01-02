"""Explicit lab-only routing; never replace an unsupported story with random visuals."""
def interior_eligible(q):
    return (q.get('scene')=='room' and q.get('location')=='room' and q.get('interior_kind') in ('kitchen','gallery','hall') and q.get('coastal_interior') is True and q.get('light')=='day' and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and isinstance(q.get('frames'),int) and q['frames']>0)
def outdoor_eligible(q):
    return (q.get('scene') in ('walk','forest','mountain','road') and q.get('location') in ('forest','mountain') and q.get('light') in ('day','twilight') and not q.get('wet') and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and isinstance(q.get('frames'),int) and q['frames']>0 and (q['scene']!='walk' or bool((q.get('actor_profile') or {}).get('id'))))
def adult(q):
    a=q.get('actor_profile')
    return bool(a and a.get('age',0)>=18 and a.get('wardrobe')=='modern_neutral')
def resolve_route(q,backend):
    if backend=='interior' and interior_eligible(q):return 'interior'
    if backend=='grounded' and outdoor_eligible(q) and adult(q):return 'grounded'
    if backend=='procedural' and outdoor_eligible(q):return 'procedural'
    if backend=='mixed':
        if interior_eligible(q):return 'interior'
        if outdoor_eligible(q):
            if adult(q):return 'grounded'
            if q.get('actor_profile') is None:return 'procedural'
    raise ValueError('Unsupported lab shot: '+str(q.get('scene'))+'/'+str(q.get('location')))
