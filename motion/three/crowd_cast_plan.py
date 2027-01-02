"""Script-specific verified model roster for adult background pedestrians."""
from pathlib import Path
import sys,json,random,hashlib
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT.parent))
from planner import plan
from scene_identity import _profile
from prepare_cast import generate
def profiles(raw):
    shots=plan(raw)
    count=max(s.get('crowd_count',0) for s in shots)
    if count==0:return []
    lead=_profile(raw)
    if lead['wardrobe']!='modern_neutral':raise ValueError('Historical crowd not yet supported')
    if count>32:raise ValueError('Crowd exceeds verified path capacity')
    out=[]
    for i in range(count):
        p=_profile(raw,role=f'background-{i:02d}')
        rng=random.Random(p['seed'])
        p.update(role=f'background-{i:02d}',female=bool(rng.randrange(2)),age=rng.randint(20,58),
                 height_m=round(rng.uniform(1.52,1.87),2),build=round(rng.uniform(.84,1.13),3),
                 hair_style=rng.choice(['short','long','cropped']))
        out.append(p)
    assert len({p['id'] for p in out})==count and lead['id'] not in {p['id'] for p in out}
    return out
def provision(raw):
    roster=profiles(raw)
    if not roster:raise ValueError('No crowd in script')
    shot=next(s for s in plan(raw) if s.get('crowd_count',0)>0)
    if shot['location'] not in ('forest','mountain') or shot.get('wet') or shot['light'] not in ('day','twilight'):raise ValueError('Only a dry adult broad terrain crowd is being proved')
    actors=generate([[{'actor_profile':p} for p in roster]])
    dest=ROOT/'vendor'/'ara-human'/'profile_tests'/'crowd_manifest.json'
    dest.write_text(json.dumps({'storySha256':hashlib.sha256(raw.encode()).hexdigest(),'actors':actors,'world':{'seed':shot['layout'],'biome':shot['location'],'light':shot['light']}},indent=2))
    return actors
if __name__=='__main__':
    provision(Path(sys.argv[1]).read_text(encoding='utf-8'))
