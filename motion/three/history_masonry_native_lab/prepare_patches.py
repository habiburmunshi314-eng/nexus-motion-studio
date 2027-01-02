"""Explicit dormant-visible masonry patch byte preparation. No scene render."""
from pathlib import Path
import argparse,json,hashlib,sys,tempfile,shutil
import numpy as np
GEN='98f48103cfc24a2ef8f5c82fae3d13b047cf78f1572d087243f180c58960aea6'
INPUT='a88e42a3c76ce089a9628048f7cc2e3636768a9957ace306a35a8bf9f30b2893'
METRICS='662acd690a388c44403735a27f832d181a651fd90241e328c46b1116405bf163'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--input',type=Path,required=True);ap.add_argument('--metrics',type=Path,required=True);ap.add_argument('--generator-root',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--lab-only',action='store_true');a=ap.parse_args()
 out=a.out.resolve()
 if not a.lab_only or a.out.is_symlink() or out.exists() or not out.is_relative_to(Path.cwd().resolve()) or not out.parent.is_dir():raise ValueError('Explicit isolated new output only')
 if sha(a.input)!=INPUT or sha(a.metrics)!=METRICS or sha(a.generator_root/'metric_masonry.py')!=GEN:raise ValueError('Source/input/proof changed')
 sys.path.insert(0,str(a.generator_root));from metric_masonry import generate_masonry,encode_maps,active_memory_plan,facade_uv_contract,array_digest,patch_size
 d=json.loads(a.input.read_text());g=json.loads(a.metrics.read_text());seed=d['plan']['seed'];c=g['stoneCandidates'][:6]
 if seed!=2142 or not 3<=len(c)<=6 or len({q['id'] for q in c})!=len(c):raise ValueError('Need only genuine actual selected surfaces')
 shapes=[[ny,nx] for nx,ny in [patch_size(q['width'],q['height']) for q in c]];memory=active_memory_plan(shapes)
 if memory['status']!='PASS_DATA_MEMORY':raise ValueError('HOLD material memory')
 by={p['id']:p for p in d['plan']['plots']};fs={(b['id'],f['side']):f for b in d['facade']['buildings'] for f in b['facades']};patches=[]
 stage=Path(tempfile.mkdtemp(prefix='.masonry-patches-',dir=out.parent))
 try:
  for i,x in enumerate(c):
   p=by[x['building']];f=fs[(x['building'],x['side'])]
   if abs(f['width']-x['width'])>1e-8 or abs(p['height']-x['height'])>1e-8:raise ValueError('Actual physical facade changed')
   uv=facade_uv_contract(f,p);r=generate_masonry(x['width'],x['height'],seed=seed,bid=x['building'],side=x['side'],lab_only=True);m=encode_maps(r,lab_only=True);ny,nx=r['stats']['shape'];rec={}
   for role,arr in [('albedo',m['albedoSRGB8']),('normal',m['normalLinear8']),('roughness',m['roughnessLinear8'])]:
    z=np.full((ny,nx,4),255,np.uint8);z[:,:,:3]=arr if arr.ndim==3 else arr[...,None];raw=z.tobytes(order='C');name=f'patch-{i}-{role}.rgba';(stage/name).write_bytes(raw);rec[role]={'file':name,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
   patches.append({'id':x['id'],'building':x['building'],'side':x['side'],'width':x['width'],'height':x['height'],'ny':ny,'nx':nx,'maps':rec,'generatorSHA':array_digest(r),'uv':uv,'style':r['stats']['style']})
  manifest={'seed':seed,'visualHold':True,'patches':patches,'memory':memory};raw=json.dumps(manifest,indent=2).encode()
  if hashlib.sha256(raw).hexdigest()!='757ce70c75f4a342f2e5cb527f03687d17c15841cb206c00b82bb38dc81a7862':raise ValueError('Exact verified patch manifest did not reproduce')
  (stage/'manifest.json').write_bytes(raw);stage.rename(out)
 finally:
  if stage.exists():shutil.rmtree(stage)
if __name__=='__main__':main()
