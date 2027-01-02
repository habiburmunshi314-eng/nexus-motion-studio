from pathlib import Path
import json,sys,hashlib,unittest
import numpy as np
from metric_masonry import generate_masonry,facade_uv_contract,array_digest,encode_maps,active_memory_plan,style_for
P=Path(sys.argv[1])
class MasonryTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    cls.d=json.loads(P.read_text());cls.p=cls.d['plan'];cls.f=cls.d['facade'];cls.by={p['id']:p for p in cls.p['plots']}
    cls.results=[];cls.shapes=[]
    # Six actual facade patches spanning all three regionally plausible stone families, two faces per building.
    for b in cls.f['buildings'][:3]:
     p=cls.by[b['id']]
     for q in b['facades'][:2]:
      out=generate_masonry(q['width'],p['height'],seed=cls.p['seed'],bid=b['id'],side=q['side'],lab_only=True)
      cls.results.append((b,q,p,out));cls.shapes.append(out['stats']['shape'])
 def test_nonrepeat_and_course_identity(self):
    hashes=[array_digest(r) for _,_,_,r in self.results];self.assertEqual(len(set(hashes)),len(hashes))
    self.assertEqual(len(set(r['stats']['style'] for _,_,_,r in self.results)),3)
    for i in range(0,len(self.results),2):
        a=self.results[i][3];b=self.results[i+1][3];self.assertEqual(a['stats']['courseEdges_m'],b['stats']['courseEdges_m']);self.assertNotEqual(array_digest(a),array_digest(b))
    for _,_,_,r in self.results:
      for q in r['stats']['oldPeriodProbe']:
       self.assertGreater(q['meanAlbedoDelta'],.014);self.assertLess(q['heightNearEqual'],.85)
 def test_physical_coherence_and_encoding(self):
    for _,_,_,r in self.results:
      s=r['stats'];dy=s['pixelMetres'][1];dx=s['pixelMetres'][0]
      h=r['heightMeters'];n=r['normalXYZ'];rough=r['roughness'];alb=r['albedoLinear']
      gy,gx=np.gradient(h,dy,dx);ref=np.stack((-gx,-gy,np.ones_like(gx)),axis=-1);ref/=np.linalg.norm(ref,axis=-1)[...,None]
      self.assertLess(float(np.max(np.abs(ref-n))),2e-6)
      mortar=rough>.91;stone=rough<.87
      self.assertGreater(int(mortar.sum()),100);self.assertGreater(int(stone.sum()),100)
      self.assertGreater(float(h[stone].mean()),float(h[mortar].mean())+.003)
      self.assertGreater(float(alb[stone].mean()),float(alb[mortar].mean())+.02)
      maps=encode_maps(r,lab_only=True)
      self.assertEqual(maps['albedoSRGB8'].dtype,np.uint8);self.assertEqual(maps['normalLinear8'].shape,n.shape);self.assertEqual(maps['roughnessLinear8'].shape,h.shape)
      decode=maps['normalLinear8'].astype(np.float32)/255*2-1
      self.assertLess(float(np.max(np.abs(decode-n))),.004)
    self.assertEqual(active_memory_plan(self.shapes)['status'],'PASS_DATA_MEMORY')
    self.assertEqual(active_memory_plan([[1024,1024]]*12)['status'],'HOLD_MEMORY')
 def test_all_apertures_uv_unchanged(self):
    before=hashlib.sha256(json.dumps(self.f,sort_keys=True).encode()).hexdigest()
    metrics=[facade_uv_contract(q,self.by[b['id']]) for b in self.f['buildings'] for q in b['facades']]
    self.assertEqual(before,hashlib.sha256(json.dumps(self.f,sort_keys=True).encode()).hexdigest())
    self.assertEqual(len(metrics),len(self.f['buildings'])*4)
    self.assertGreater(sum(m['metricEdgeChecks'] for m in metrics),500)
    self.geometry={'facades':len(metrics),'metricEdges':sum(m['metricEdgeChecks'] for m in metrics),'sharedUVPhase':sum(m['sharedPhaseChecks'] for m in metrics),'area_m2':sum(m['area_m2'] for m in metrics)}
    print('All actual facade aperture/UV geometry',self.geometry)
 def test_negative_deterministic(self):
    b,q,p,r=self.results[0]
    with self.assertRaises(ValueError):generate_masonry(q['width'],p['height'],seed=self.p['seed'],bid=b['id'],side=q['side'])
    with self.assertRaises(ValueError):generate_masonry(100,p['height'],seed=self.p['seed'],bid=b['id'],side=q['side'],lab_only=True)
    with self.assertRaises(ValueError):encode_maps(r)
    same=generate_masonry(q['width'],p['height'],seed=self.p['seed'],bid=b['id'],side=q['side'],lab_only=True)
    self.assertEqual(array_digest(r),array_digest(same))
    alternate=generate_masonry(q['width'],p['height'],seed=self.p['seed']+1,bid=b['id'],side=q['side'],lab_only=True)
    self.assertNotEqual(array_digest(r),array_digest(alternate))
 @classmethod
 def tearDownClass(cls):
    summary={'seed':cls.p['seed'],'visualHold':True,'patches':[{'building':b['id'],'side':q['side'],'sha256':array_digest(r),'stats':r['stats']} for b,q,p,r in cls.results],'memory':active_memory_plan(cls.shapes)}
    print('Proof summary',json.dumps(summary))
if __name__=='__main__':unittest.main(argv=[sys.argv[0]],verbosity=2)
