"""Convert the same immutable story actor profile into explicit clothed asset parameters.
Only adults and civilian walking are approved by this candidate. No random clothing,
weapons, accessories, or identity changes between shots. Actual visual QA is separate.
"""
import json, re, random
from pathlib import Path
TOPS=('techwear_jacket','fatigue_shirt','uniform_shirt_long')
BOTTOMS=('techwear_pants','uniform_trousers','fatigue_pants')
def bounded(n,lo=0.0,hi=1.0): return max(lo,min(hi,float(n)))
def rgb(number): return f'#{int(number)&0xffffff:06x}'
def from_profile(p):
    if not isinstance(p,dict) or not p.get('id') or int(p['age'])<18:
        raise ValueError('Adult immutable profile required for this lab')
    if p.get('wardrobe')!='modern_neutral':
        raise ValueError('Historical costumes require separate visual proof')
    seed=int(p['seed'])
    if not re.fullmatch('[0-9a-f]{16}',p['id']):raise ValueError('Invalid identity ID')
    ancestry=((.8,.1,.1),(.1,.8,.1),(.1,.1,.8))[(seed//11)%3]
    female=bool(p['female'])
    age=int(p['age'])
    # Existing generator's MakeHuman macro continuum: age 25 ~= 0.5, 90 ~= 1.
    # Tune requested height on actual exported bounds in the renderer, not this slider.
    age_slider=bounded(.1875+(age-11)*.3125/14 if age < 25 else .5+(age-25)/130,.34,1)
    height=bounded(.5+(float(p['height_m'])-1.7)/1.5,.28,.68)
    top=TOPS[seed%len(TOPS)]; bottom=BOTTOMS[(seed//3)%len(BOTTOMS)]
    hair=(('ponytail01','long01','braid01')[(seed//7)%3] if p['hair_style']=='long' else ('bob01','bob02','short02')[(seed//7)%3]) if female else (('buzz','short01','short03')[(seed//7)%3] if p['hair_style']=='cropped' else ('short02','short03','short04')[(seed//7)%3])
    appearance=p.get('appearance_version')
    if appearance not in (None,'clear-eyes-v1'):raise ValueError('Unknown appearance version')
    # Short03 in the pinned catalog is a long side fringe that occluded an
    # eye in both actual portrait views. Keep the face and seed; choose one
    # of two tested unobstructed short styles only for versioned new plans.
    if appearance=='clear-eyes-v1' and hair=='short03':hair=('short04','short01')[seed%2]
    return {'seed':seed,'name':p['id'],'gender':0 if female else 1,'age':age_slider,
            'muscle':bounded(.5+(float(p['build'])-1)*1.5,.25,.7),'weight':bounded(.5+(float(p['build'])-1)*2,.2,.8),'height':height,
            'african':ancestry[0],'asian':ancestry[1],'caucasian':ancestry[2],'hair':hair,'hairTint':rgb(p['hair']),'hairColor':rgb(p['hair']),
            'outfit':'none','top':top,'bottom':bottom,'shoes':(('shoes01','shoes02','shoes03')[(seed//17)%3] if not female else ('shoes03','shoes04','shoes01')[(seed//17)%3]),
            'garmentStyles':{top:{'pattern':'solid','color':rgb(p['shirt']),'color2':rgb(p['shirt'])},bottom:{'pattern':'solid','color':rgb(p['trousers']),'color2':rgb(p['trousers'])}},
            'rig':'game','restPose':'A','animations':False,'weapon':'none','tattoos':[],'accessories':[],'underwear':True,'detail':'medium'}
def write_profiles(plans,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    seen={}
    for plan in plans:
        for shot in plan:
            p=shot.get('actor_profile')
            if p is None:continue
            params=from_profile(p)
            key=p['id']
            if key in seen and seen[key]!=params:raise ValueError('Identity conflict')
            seen[key]=params
    for key,value in seen.items():
        path=out/(key+'.json')
        path.write_text(json.dumps(value,indent=2))
    return seen

def apply_face_variation(params,catalog):
    """Only catalog-backed ordinary facial morphs, deterministically selected."""
    safe=re.compile(r'face|head|nose|mouth|eye|ear|chin|cheek|forehead',re.I)
    items=[s for group in catalog.get('sliders',[]) if safe.search(str(group.get('category',''))+' '+str(group.get('group',''))) for s in group.get('sliders',[]) if isinstance(s.get('id'),str)]
    unique={s['id']:s for s in items}
    if len(unique)<8:raise ValueError('Facial slider catalog is incomplete')
    rng=random.Random(int(params['seed']))
    chosen=rng.sample(sorted(unique),min(12,len(unique)))
    return {**params,'modifiers':{key:round(rng.uniform(-.40,.40) if unique[key].get('bipolar') else rng.uniform(.02,.25),4) for key in chosen}}
