"""Actual offline plan admission vs narrow subject review; no rendering."""
import json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'three'))
from three.script_preflight import preflight
from three.strict_subject_coverage import find_requirements,MAX_FINDINGS

GAPS={
 'horse_or_carriage':'An empty wooden carriage rolls along an old paved road.',
 'volcano_eruption':'A volcano erupts in a mountainous landscape in daylight.',
 'fish_swimming':'Fish swim through a clear river in a forest.',
 'object_pickup':'A man picks up a small box in a forest clearing in daylight.',
 'bridge_crossing':'A woman crosses a small wooden bridge over a forest stream.',
}
EXACT=(
 ('Subah shaant samundari tat par car ferry chalti hai.','civilian_ferry'),
 ('Subah sookhi shaant shehri sadak par city bus chalti hai.','city_bus'),
 ('In a dry forest in daylight, an adult man walks along the trail.','rocketbox_walk'),
 ('Subah sookhe jungle mein ek aadmi kursi par baitha hai.','rocketbox_seat'),
 ('Subah sookhe jungle mein ek aadmi kursi par baithta hai.','rocketbox_sit'),
 ('In a dry forest in daylight, an adult man picks up a slim carton from a wooden table.','rocketbox_pickup'),
 ('Subah sookhe jungle mein ek aadmi mez se patla dibba uthata hai.','rocketbox_pickup'),
 ('In a dry forest in daylight, an adult man sips from a cup.','rocketbox'),
 ('In a dry forest in daylight, an adult woman knocks on a closed wooden cabin door.','rocketbox'),
 ('Subah pahaadi jungle mein jharna behta hai.','waterfall'),
 ('Subah shaant samundar mein fishing boat chalti hai.','ocean'),
 ('Fictional volcanic mountain erupts with glowing lava and ash at dusk.','volcano'),
 ('Medaka rice fish swim in a clear shallow freshwater stream in daylight.','medaka'),
 ('Subah shaant sookhi jangli kacchi sadak par lakdi ki ghodagadi chalti.','horse_cart'),
)
GENERIC=(
 'A forested mountain panorama in daylight.',
 'Clouds drift above a quiet mountain forest in daylight.',
 'A misty forested mountain panorama in daylight.',
)
class StrictSubjectTests(unittest.TestCase):
 def test_actual_five_preflight_false_positive_gaps_held(self):
  for requirement,text in GAPS.items():
   with self.subTest(requirement=requirement):
    old=preflight(text);new=preflight(text,strict_subject_coverage=True)
    if requirement=='horse_or_carriage':
     # The new explicit wooden carriage guard rejects unsupported variants
     # before generic planning; the strict subject finding must still remain.
     self.assertEqual(old['status'],'plan_rejected')
     self.assertEqual(new['status'],'plan_rejected')
     self.assertEqual(new['subject_coverage']['route_evidence'],{})
    else:
     self.assertEqual(old['status'],'plan_valid_not_rendered')
     self.assertEqual(new['status'],'visual_review_held')
     self.assertEqual(new['plan_status'],old['status']);self.assertEqual(new['plan_id'],old['plan_id'])
     self.assertEqual(new['routes'],old['routes'])
    self.assertEqual(new['quality_unknown'],True)
    c=new['subject_coverage'];self.assertEqual(c['known_requirements_held'],1)
    self.assertEqual(c['findings'][0]['requirement'],requirement)
    self.assertNotIn(text,str(new))
 def test_generic_landscape_remains_valid_not_claimed_exact(self):
  for text in GENERIC:
   with self.subTest(text=text):
    old=preflight(text);new=preflight(text,strict_subject_coverage=True)
    self.assertEqual(new['status'],old['status'])
    c=new.pop('subject_coverage')
    self.assertEqual(c['status'],'generic_environment_or_mixed_route_only')
    self.assertEqual(c['known_requirements_held'],0)
    self.assertEqual(c['route_evidence']['procedural']['evidence'],{'generic_environment_or_actor_only':old['shots']})
    self.assertEqual(new,old)
 def test_actual_verified_routes_not_held(self):
  for text,route in EXACT:
   with self.subTest(route=route,text=text):
    r=preflight(text,strict_subject_coverage=True)
    self.assertEqual(r['status'],'plan_valid_not_rendered')
    c=r['subject_coverage'];self.assertEqual(c['known_requirements_held'],0)
    self.assertEqual(c['route_evidence'][route]['evidence'],{'registered_exact_route_contract_checked':r['shots']})
    self.assertIn(route,c['route_evidence'][route]['registered_contracts'])
 def test_unregistered_explicit_route_guard_not_overclaimed(self):
  r=preflight('A fictional empty medieval city street in daylight.',strict_subject_coverage=True)
  self.assertEqual(r['subject_coverage']['route_evidence']['historical']['evidence'],{'explicit_route_guard_checked_not_catalog_verified':r['shots']})
 def test_exact_route_elsewhere_does_not_clear_missing_subject(self):
  script=EXACT[0][0]+'\n'+GAPS['fish_swimming']
  r=preflight(script,strict_subject_coverage=True)
  self.assertEqual(r['status'],'visual_review_held')
  self.assertEqual(r['subject_coverage']['findings'][0]['line'],2)
  self.assertIn('civilian_ferry',r['subject_coverage']['route_evidence'])
 def test_exact_carton_pickup_does_not_clear_generic_pickup(self):
  text='In a dry forest in daylight, an adult man picks up a slim carton from a wooden table.'
  report=preflight(text+'\nA small box is picked up in a forest clearing in daylight.',strict_subject_coverage=True)
  self.assertEqual(report['status'],'visual_review_held')
  self.assertEqual(report['subject_coverage']['known_requirements_held'],1)
  self.assertEqual(report['subject_coverage']['findings'][0]['line'],2)
 def test_exact_medaka_only_same_clause(self):
  text='Medaka rice fish swim in a clear shallow freshwater stream in daylight.'
  report=preflight(text+'\n'+GAPS['fish_swimming'],strict_subject_coverage=True)
  self.assertEqual(report['status'],'visual_review_held')
  self.assertEqual(report['subject_coverage']['known_requirements_held'],1)
  self.assertEqual(report['subject_coverage']['findings'][0]['line'],2)
  self.assertIn('medaka',report['subject_coverage']['route_evidence'])
 def test_exact_fictional_volcano_only_same_clause(self):
  text='Fictional volcanic mountain erupts with glowing lava and ash at dusk.'
  report=preflight(text+'\n'+GAPS['volcano_eruption'],strict_subject_coverage=True)
  self.assertEqual(report['status'],'visual_review_held')
  self.assertEqual(report['subject_coverage']['known_requirements_held'],1)
  self.assertEqual(report['subject_coverage']['findings'][0]['line'],2)
  self.assertIn('volcano',report['subject_coverage']['route_evidence'])
 def test_exact_horse_cart_only_same_literal_full_group(self):
  from three.strict_subject_coverage import coverage_report
  from plan_lab_job import build
  text='Subah shaant sookhi jangli kacchi sadak par lakdi ki ghodagadi chalti.'
  unknowns=('A horse walks along the forest trail.','A rider travels on horseback.','Subah pahaadi raaste par ghoda chalta hai.')
  rows,n,_=find_requirements(text);self.assertEqual(n,1);self.assertEqual(rows[0]['requirement'],'horse_or_carriage')
  shots,_,meta=build(text)
  for other in unknowns:
   with self.subTest(other=other):
    report=coverage_report(text+'\n'+other,shots,meta)
    self.assertEqual(report['known_requirements_held'],1);self.assertEqual(report['findings'][0]['line'],2)
    self.assertEqual(find_requirements(other)[1],1)
  self.assertEqual(coverage_report(text,shots,meta)['known_requirements_held'],0)
  # Exact route cannot clear a different sentence, incomplete caption, a
  # smoke-shortened group, or a second occurrence without its own route.
  self.assertEqual(coverage_report(unknowns[0],shots,meta)['known_requirements_held'],1)
  short,_,sm=build(text,smoke_frames=1)
  self.assertEqual(coverage_report(text,short,sm)['known_requirements_held'],1)
  self.assertEqual(coverage_report(text+'\n'+text,shots,meta)['known_requirements_held'],1)
  self.assertEqual(preflight(text+'\n'+unknowns[0],strict_subject_coverage=True)['status'],'plan_rejected')
 def test_roman_hinglish_unverified_requirements(self):
  phrases={
   'horse_or_carriage':'Subah pahaadi raaste par ghoda chalta hai.',
   'volcano_eruption':'Subah pahaadon mein jwalamukhi phat raha hai.',
   'fish_swimming':'Jungle ki nadi mein machhli tairti hai.',
   'object_pickup':'Jungle mein aadmi chhota dabba uthata hai.',
   'bridge_crossing':'Mahila lakdi ke pul ko paar karti hai.',
  }
  for requirement,text in phrases.items():
   with self.subTest(requirement=requirement):
    rows,n,scanned=find_requirements(text)
    self.assertTrue(scanned);self.assertEqual(n,1);self.assertEqual(rows[0]['requirement'],requirement)
 def test_not_generic_word_or_unrelated_action_matching(self):
  cases=(
   'A pickup truck is on a road.','A man picks up speed while holding a cup.',
   'A carriage return separates text.','The mountain has no horse.','A forest without any horse.',
   'Fish do not swim.','A volcano does not erupt.','A man does not pick up a small box.',
   'No fish swim in a forest river.','A woman walks in forest without a horse.',
   'Fish are still and a woman swims.','A person crosses a field by a bridge.',
   'A fisherman travels in a fishing boat.','A woman is already holding a phone.',
   'A man stands up in a forest.','A person walks along a forest trail.',
  )
  for text in cases:
   with self.subTest(text=text):self.assertEqual(find_requirements(text)[1],0)
 def test_unrelated_negation_not_used_to_clear_positive_subject(self):
  rows,n,_=find_requirements('No mountains surround a horse.')
  self.assertEqual(n,1);self.assertEqual(rows[0]['requirement'],'horse_or_carriage')
 def test_sentence_not_caption_fragments_and_comment_ignored(self):
  text='# editorial comment fish swim\n'+GAPS['fish_swimming']+' '+GAPS['bridge_crossing']
  rows,n,_=find_requirements(text)
  self.assertEqual(n,2)
  self.assertEqual([(x['line'],x['clause']) for x in rows],[(2,1),(2,2)])
 def test_rejected_plan_keeps_original_status_and_reports_known_gap(self):
  text='Fish swim through a wet tropical river in a forest.'
  r=preflight(text,strict_subject_coverage=True)
  self.assertEqual(r['status'],'plan_rejected')
  self.assertEqual(r['subject_coverage']['findings'][0]['requirement'],'fish_swimming')
  self.assertEqual(r['subject_coverage']['route_evidence'],{})
 def test_bounded_diagnostics_never_silently_clear_gap(self):
  text='\n'.join(['Fish swim in a river.']*(MAX_FINDINGS+3))
  rows,n,scanned=find_requirements(text)
  self.assertTrue(scanned);self.assertEqual(n,MAX_FINDINGS+3);self.assertEqual(len(rows),MAX_FINDINGS)
  r=preflight(text,strict_subject_coverage=True)
  self.assertEqual(r['subject_coverage']['omitted_findings'],3)
 def test_cli_default_success_but_strict_nonzero_and_no_raw_text(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'script.txt';p.write_text(GAPS['object_pickup'])
   cmd=[sys.executable,'-m','three.script_preflight',str(p)]
   env={**os.environ,'PYTHONPATH':str(HERE)+os.pathsep+str(HERE/'three')}
   a=subprocess.run(cmd,cwd=HERE,env=env,text=True,capture_output=True)
   b=subprocess.run(cmd+['--strict-subject-coverage'],cwd=HERE,env=env,text=True,capture_output=True)
   self.assertEqual(a.returncode,0,a.stderr);self.assertEqual(b.returncode,2,b.stderr)
   self.assertEqual(json.loads(b.stdout)['status'],'visual_review_held');self.assertNotIn(GAPS['object_pickup'],b.stdout)
if __name__=='__main__':unittest.main()
