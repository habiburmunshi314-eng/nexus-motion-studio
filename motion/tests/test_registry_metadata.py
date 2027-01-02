"""Read-only metadata descriptors, existing real route guard smoke."""
from pathlib import Path
import sys,unittest
from dataclasses import replace
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE/'three'));sys.path.insert(0,str(HERE))
from plan_lab_job import build
from scene_route import resolve_route
from three.registry_metadata import METADATA,describe_existing

UNRELATED=(
 'In a dry forest in daylight, an adult man waves.',
 'A misty forested mountain panorama in daylight.',
 'A forested conifer mountain panorama in daylight.',
 'Imagined empty medieval market awnings sway in daylight.',
 'Subah pahaadi ghati mein bhaap ki train chalti hai.',
 'Subah pahaadi samundari tat par regional turboprop udta hai.',
 'Subah pahaadi jungle mein jharna behta hai.',
 'Subah shaant samundar mein fishing boat chalti hai.',
)
class MetadataTests(unittest.TestCase):
 def test_fourteen_existing_descriptors(self):
  rows={
   'steam_rail':UNRELATED[4], 'civilian_aircraft':UNRELATED[5],
   'market_cloth':UNRELATED[3], 'scenic_mist':UNRELATED[1],
   'far_fir':UNRELATED[2], 'rocketbox':UNRELATED[0],
   'rocketbox_walk':'In a dry forest in daylight, an adult man walks along the trail.',
   'rocketbox_seat':'Subah sookhe jungle mein ek aadmi kursi par baitha hai.',
   'rocketbox_sit':'Subah sookhe jungle mein ek aadmi kursi par baithta hai.',
   'rocketbox_pickup':'In a dry forest in daylight, an adult man picks up a slim carton from a wooden table.',
   'city_bus':'Subah sookhi shaant shehri sadak par city bus chalti hai.',
   'schwarzschild':'A non-rotating black hole with a glowing gas disk.',
   'civilian_ferry':'A car ferry sails through calm coastal waters in daylight.',
   'windmill':'Subah pahaadi maidan mein purani hawa ki chakki ghoomti hai.',
   'historical_fort':'A fictional stone fort courtyard in daylight.',
   'historical_library':'A fictional old stone library reading hall in daylight.',
   'volcano':'Fictional volcanic mountain erupts with glowing lava and ash at dusk.',
   'medaka':'Medaka rice fish swim in a clear shallow freshwater stream in daylight.',
   'horse_cart':'Subah shaant sookhi jangli kacchi sadak par lakdi ki ghodagadi chalti.',
  }
  self.assertEqual(set(rows),set(METADATA))
  for name,text in rows.items():
   with self.subTest(name=name):
    p,t,m=build(text);before=dict(p[0]);r=METADATA[name]
    self.assertEqual(r.auto_select,False)
    self.assertEqual(describe_existing(p[0],resolve_route=resolve_route),(r,))
    self.assertEqual(p[0],before)
    self.assertEqual(r.verify_provenance(),r.source_snapshot_digest)
    self.assertEqual(r.render_route,m['routes'][0])
    self.assertEqual(r.shard_frames,max(x['end']-x['start'] for x in t))
 def test_unclaimed_no_automatic_selection(self):
  self.assertEqual(describe_existing({'text':UNRELATED[0]},resolve_route=resolve_route),())
  p,t,m=build(UNRELATED[-1])
  self.assertEqual(describe_existing(p[0],resolve_route=resolve_route),())
 def test_bad_metadata_tags_fail_closed(self):
  p,_,_=build(UNRELATED[4]);q=p[0]
  for edits in ({'steam_rail':'bad'}, {'rail_group':True}, {'wet':True},
                {'civilian_aircraft':'regional-turboprop-v1'}, {'scenic_mist':'valley-density-v1'},
                {'ocean_route':'fishing-boat-v1'},{'schwarzschild_route':'schwarzschild-disk-v1'},{'city_bus':'non-step-city-bus-v1'},{'fort_alias':'explicit-route-alias-v1'},{'windmill_group':0},{'ferry_group':0}):
   with self.subTest(edits=edits), self.assertRaises(ValueError):
    describe_existing({**q,**edits},resolve_route=resolve_route)
 def test_shared_flag_family_and_orphan_roles(self):
  p,_,_=build('In a dry forest in daylight, an adult man walks along the trail.')
  q=p[0]
  self.assertEqual(describe_existing(q,resolve_route=resolve_route),(METADATA['rocketbox_walk'],))
  for edit in ({'rocketbox_version':'rocketbox-stationary-v1'},{'rocketbox_version':'unknown'},
               {'rocketbox_prop':'held-cup-v1'}):
   with self.assertRaises(ValueError):describe_existing({**q,**edit},resolve_route=resolve_route)
  for orphan in ({'rocketbox_group':0},{'market_cloth_roles':['awning']},{'blackhole_style':'push'}):
   with self.assertRaises(ValueError):describe_existing(orphan,resolve_route=resolve_route)
 def test_metadata_tamper_no_execution(self):
  r=METADATA['steam_rail']
  for changes in ({'auto_select':True},{'page':'../../x.html'},{'prepare':('evil.py',)}):
   with self.assertRaises(ValueError):replace(r,**changes)
  changed=replace(r,provenance=((r.provenance[0][0],'a'*64),))
  with self.assertRaises(ValueError):changed.verify_provenance()
if __name__=='__main__':unittest.main()
