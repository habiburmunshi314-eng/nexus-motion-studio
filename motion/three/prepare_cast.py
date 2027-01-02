"""Generate immutable clothed actor assets for every unique profile in any supported plan."""
from pathlib import Path
import json,hashlib,subprocess,sys
from human_profiles import from_profile,apply_face_variation
from prepare_humans import GEN
from wardrobe_profiles import candidate
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def generate(plans,*,textured_lead=False):
 if not isinstance(textured_lead,bool):raise ValueError('Explicit wardrobe mode required')
 out=GEN/'profile_tests';out.mkdir(parents=True,exist_ok=True)
 catalog=json.loads((GEN/'public/assets/catalog.json').read_text())
 profiles={}
 for plan in plans:
  for shot in plan:
   p=shot.get('actor_profile')
   if not p:continue
   ident=p['id'];use_textured=textured_lead and p.get('role')=='lead'
   base=candidate(p) if use_textured else from_profile(p)
   if use_textured and base['outfit'] not in {x['id'] for x in catalog.get('outfits',[])}:raise ValueError('Missing audited source outfit')
   params=apply_face_variation(base,catalog)
   if ident in profiles and profiles[ident]!=(p,params):raise ValueError('Actor identity conflict')
   profiles[ident]=(p,params)
 if not profiles:raise ValueError('Grounded cast requires at least one adult actor')
 manifest_path=out/'cast_manifest.json'
 previous={a['id']:a for a in json.loads(manifest_path.read_text()).get('actors',[])} if manifest_path.exists() else {}
 actors=[]
 for ident,(profile,params) in profiles.items():
  cfg=out/(ident+'.json');model=out/(ident+'.glb');old=previous.get(ident)
  if not (old and old.get('profile')==profile and cfg.is_file() and json.loads(cfg.read_text())==params and model.is_file() and digest(model)==old.get('sha256')):
   cfg.write_text(json.dumps(params,indent=2));subprocess.run(['node','--import','tsx','scripts/export-cli.ts','--params',str(cfg),'--formats','glb','--detail',params['detail'],'--out',str(out)],cwd=GEN,check=True)
  with model.open('rb') as f:
   if f.read(4)!=b'glTF':raise ValueError('Invalid GLB')
  record={'id':ident,'profile':profile,'sha256':digest(model),'configSha256':digest(cfg)}
  if textured_lead and profile.get('role')=='lead':record.update(wardrobeMode='textured_full_v1',outfit=params['outfit'],detail=params['detail'])
  actors.append(record)
 if len({a['sha256'] for a in actors})!=len(actors):raise ValueError('Different profiles have identical GLB bytes')
 tmp=manifest_path.with_suffix('.tmp');tmp.write_text(json.dumps({'actors':actors},indent=2));tmp.replace(manifest_path)
 print('Generated/verified immutable cast',len(actors))
 return actors
if __name__=='__main__':generate([json.loads(Path(p).read_text()) for p in sys.argv[1:]])
