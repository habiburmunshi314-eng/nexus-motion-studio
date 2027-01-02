from pathlib import Path
import copy,hashlib,json,sys,unittest
from collections import Counter
from shapely.geometry import Polygon,box
ROOT=Path(__file__).resolve().parent
MANIFEST_SHA='0c11c14a50b7e0758d301b05a5526cac9b70a81f7adc4665f90206cfb803cdc2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_source(root=ROOT):
    p=root/'source_manifest.json'
    if p.is_symlink() or sha(p)!=MANIFEST_SHA:raise ValueError('Source manifest tampered')
    d=json.loads(p.read_text())
    for n,h in d['localFiles'].items():
        q=root/n
        if q.is_symlink() or sha(q)!=h:raise ValueError('Pinned source tampered')
    return d
verify_source()
from timber_graph import compile_joinery,mesh_member
INPUTS=[Path(x) for x in sys.argv[1:]]
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    if len(INPUTS)!=2:raise ValueError('Need two actual generated native inputs')
    cls.data=[json.loads(p.read_text()) for p in INPUTS]
    cls.result=[compile_joinery(d['plan'],d['facade'],lab_only=True) for d in cls.data]
 def test_actual_geometry(self):
    counts={2140:(451,902,64),2141:(485,970,64)}
    for d,r in zip(self.data,self.result):
        self.assertEqual(r['status'],'PASS_DATA_JOINERY');self.assertTrue(r['visualHold'])
        self.assertEqual((r['geometryMetrics']['nativeMeshSpecs'],r['joints'],r['acceptedSections']),counts[r['seed']])
        facades={(b['id'],f['side']):f for b in d['facade']['buildings'] for f in b['facades']}
        for s in r['sections']:
            f=facades[(s['building'],s['side'])];members={q['id']:q for q in s['members']};pg={k:Polygon(v['polygon_xy']) for k,v in members.items()}
            links=Counter(q['member'] for q in s['joints'])
            for k,m in members.items():
                if m['role']=='source_rail':
                    self.assertNotIn('mesh',m);continue
                self.assertEqual(links[k],2)
                self.assertTrue(all(pg[k].distance(box(o['x0'],o['y0'],o['x1'],o['y1']))>=.035-1e-7 for o in f['preexisting_openings']))
                mesh=m['mesh'];edges=Counter()
                for face in mesh['triangles']:
                    self.assertEqual(len(set(face)),3)
                    for a,b in zip(face,face[1:]+face[:1]):edges[tuple(sorted((a,b)))]+=1
                self.assertTrue(all(v==2 for v in edges.values()))
                self.assertAlmostEqual(mesh['volume_m3'],pg[k].area*m['depth_m'],places=8)
            for q in s['joints']:
                a,b=members[q['member']],members[q['anchor']]
                actual=pg[a['id']].boundary.intersection(pg[b['id']].boundary).length
                self.assertAlmostEqual(actual,q['length_m'],places=7)
                self.assertAlmostEqual(actual*min(a['depth_m'],b['depth_m']),q['bearingArea_m2'],places=8)
                self.assertGreaterEqual(q['bearingArea_m2'],.0045)
 def test_deterministic(self):
    d=self.data[0];self.assertEqual(self.result[0],compile_joinery(d['plan'],d['facade'],lab_only=True))
 def test_negative_gates(self):
    d=self.data[0]
    with self.assertRaises(ValueError):compile_joinery(d['plan'],d['facade'])
    with self.assertRaises(ValueError):mesh_member(Polygon([(0,0),(1,1),(0,1),(1,0)]),.1)
    with self.assertRaises(ValueError):mesh_member(box(0,0,1,1),-.1)
    f=copy.deepcopy(d['facade']);f['buildings'][0]['id']='tampered'
    with self.assertRaises(ValueError):compile_joinery(d['plan'],f,lab_only=True)
    f=copy.deepcopy(d['facade'])
    for b in f['buildings']:
        for q in b['facades']:q['trim']=[t for t in q['trim'] if t['role']!='story_beam']
    held=compile_joinery(d['plan'],f,lab_only=True)
    self.assertEqual(held['status'],'HOLD_JOINERY');self.assertEqual(held['sections'],[])
 def test_source_tamper(self):
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);(root/'source_manifest.json').write_text('{}')
        with self.assertRaises(ValueError):verify_source(root)
if __name__=='__main__':unittest.main(argv=[sys.argv[0]],verbosity=2)
