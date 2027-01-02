from pathlib import Path
import hashlib,json,sys,math,tempfile,unittest
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parent
PIN='a73f4750d94ed42e17f45d6595003ffc78a759f21441072c2a885befbf483b9f'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_manifest(path=ROOT/'source_manifest.json'):
 if path.is_symlink() or sha(path)!=PIN:raise ValueError('Source manifest tampered')
 m=json.loads(path.read_text())
 for n,h in m['localFiles'].items():
  p=ROOT/n
  if p.is_symlink() or sha(p)!=h:raise ValueError('Source byte mismatch')
 return m
m=verify_manifest()
from history_script_binding import parse_script,compile_script,obj_digest
PROOFS=Path(sys.argv[1])
class BindingTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.p={}
  for n,h in m['proofs'].items():
   f=PROOFS/n
   if sha(f)!=h:raise ValueError('Actual proof hash changed '+n)
   cls.p[n]=json.loads(f.read_text())
 def test_script_semantic_and_roster_identity(self):
  v=self.p['proof-village.json'];t=self.p['proof-town.json'];market=self.p['proof-market.json']
  self.assertEqual({v['intent']['worldSeed'],t['intent']['worldSeed'],market['intent']['worldSeed']},{1461020685,2718215884,3338370601})
  for q,count in [(v,13),(t,19)]:
   self.assertEqual(q['status'],'PASS_DATA_SCRIPT_WORLD');self.assertEqual(q['sourceGeometryMetrics']['buildingCount'],count)
   self.assertEqual(q['sourcePlanSHA256'],obj_digest(q['plan']));self.assertEqual(q['sourceFacadeSHA256'],obj_digest(q['facade']));self.assertEqual(q['sourceJoinerySHA256'],obj_digest(q['joinery']))
   self.assertEqual(q['worldRosterSHA256'],obj_digest(q['worldRoster']))
   self.assertEqual([x['caption'] for x in q['captionBindings']],q['intent']['originalScript'].splitlines())
   self.assertEqual(q['intent'],parse_script(q['intent']['originalScript'],q['intent']['requestedSeed']))
   self.assertEqual(q['worldRoster']['props'],[]);self.assertIsNone(q['worldRoster']['crowd'])
   self.assertTrue(q['fullNativeVisual'].startswith('HOLD'))
  self.assertEqual(t['captionBindings'][1]['roleIDs'],t['captionBindings'][2]['roleIDs'])
  self.assertNotEqual(v['worldRoster']['actors'][0]['id'],t['worldRoster']['actors'][0]['id'])
  self.assertEqual(market['status'],'HOLD_DENSITY');self.assertNotIn('worldRoster',market);self.assertEqual(market['intent']['occupancy'],'busy');self.assertEqual(market['intent']['props'],['awning'])
 def test_actual_route_and_entrance_geometry(self):
  for name in ('proof-village.json','proof-town.json'):
   q=self.p[name];plan=q['plan'];route=q['worldRoster']['walkRoute'];line=LineString(route['points'])
   self.assertGreaterEqual(line.length,8);self.assertEqual(route['clearCorridor_m'],1.5)
   self.assertTrue(all(not line.buffer(.75).intersects(Polygon(p['footprint'])) for p in plan['plots']))
  q=self.p['proof-town.json'];p=q['plan'];b=q['captionBindings'][-1]['sourceEntranceRef'];self.assertEqual(b['routeEndpoint'],q['worldRoster']['walkRoute']['points'][-1])
  connector=LineString([b['routeEndpoint'],b['streetRef']]);access=LineString([b['streetRef'],b['xz']])
  paved=unary_union([LineString(r['points']).buffer(r['width']/2) for r in p['roads']]+[Polygon(p['plaza'])])
  self.assertTrue(paved.buffer(1e-7).covers(connector.buffer(.30)))
  self.assertTrue(all(not connector.buffer(.30).intersects(Polygon(x['footprint'])) for x in p['plots']))
  self.assertTrue(all(not access.buffer(.30,cap_style=2).intersects(Polygon(x['footprint'])) for x in p['plots'] if x['id']!=b['building']))
 def test_crowd_contract_not_actual_market(self):
  q=self.p['proof-crowd-capacity-test-only.json'];t=self.p['proof-town.json'];self.assertTrue(q['testOnly'] and q['notActualMarketScriptWorld']);self.assertEqual(q['sourceTownID'],t['intent']['worldID'])
  c=q['reservation'];self.assertEqual(len(c['slots']),12);self.assertTrue(c['nativeCrowd'].startswith('HOLD'))
  central=unary_union([LineString(r['points']).buffer(.75) for r in t['plan']['roads']])
  entrances=[LineString([b['entrance'],b['street_camera_point']]).buffer(.45,cap_style=2) for b in t['facade']['buildings']]
  paved=unary_union([LineString(r['points']).buffer(r['width']/2) for r in t['plan']['roads']]+[Polygon(t['plan']['plaza'])])
  prop=Polygon(q['explicitProp']['xz'])
  for i,a in enumerate(c['slots']):
   p=Point(a['xz']);self.assertTrue(paved.buffer(-.35).contains(p));self.assertGreaterEqual(p.distance(central),.35-1e-7)
   self.assertTrue(all(p.distance(x)>=.35-1e-7 for x in entrances+[prop]))
   self.assertTrue(all(p.distance(Polygon(x['footprint']))>=.35-1e-7 for x in t['plan']['plots']))
   for b in c['slots'][i+1:]:self.assertGreaterEqual(math.dist(a['xz'],b['xz']),1.2-1e-7)
 def test_strict_negative_and_exact_text(self):
  bad=['Medieval London town.\nA merchant walks along the street.','Fictional medieval European town.\nA merchant walks in London.','Fictional medieval European town.\nA merchant walks in 1450.','Fictional medieval European market.\nBusy market.\nQuiet market.','Fictional medieval European town.\nBusy market.','Fictional medieval European village.\nA plane flies overhead.','Fictional medieval European village.\nA merchant no awning.','Fictional medieval European market.\nA merchant walks along the street.']
  for s in bad:
   with self.assertRaises(ValueError,msg=s):parse_script(s,1)
  s='Kalpanik medieval European gaon.\r\nGaon shaant hai.\r\nEk villager gali mein chalta hai.'
  p=parse_script(s,7);self.assertEqual(p['originalScript'],s);self.assertEqual([x['caption'] for x in p['captions']],s.splitlines())
  self.assertNotEqual(p['worldSeed'],parse_script(s.replace('shaant','shant'),7)['worldSeed'])
  with self.assertRaises(ValueError):compile_script(s,7,base=Path('.'))
 def test_manifest_tamper(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'bad.json';p.write_text('{}')
   with self.assertRaises(ValueError):verify_manifest(p)
if __name__=='__main__':unittest.main(argv=[sys.argv[0]],verbosity=2)
