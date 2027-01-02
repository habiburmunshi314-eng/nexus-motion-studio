"""Exact committed source roster tests; no asset fetch, render, or live route."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from three.script_to_scene_intent import script_to_intent
from three.script_cast_binding import (CastBindingHold, verified_roster,
                                        propose_identity_batch,validate_identity_proposal)

SCRIPTS=[
 "In a wide modern woodland called grove, Arin walks forward. Then they stop. Arin turns left.",
 "In a small modern grassland called plain, Bina waits. Bina walks forward.",
 "In a vast modern tropical forest called green, Cato walks forward. Cato turns right.",
 "Ek bade aadhunik ghane jungle naam vanpath mein, Dina aage chalti hai. Phir woh rukti hai.",
 "In a wide modern mountain valley called summit, Eli walks forward. In a modern grassland called base, Eli waits. Back in summit, Eli turns left.",
]
F1,F8,M1,M4,M12="Female_Adult_01","Female_Adult_08","Male_Adult_01","Male_Adult_04","Male_Adult_12"

def fixture(stories=SCRIPTS):
    batch=[{"script":s,"result":script_to_intent(s)}for s in stories]
    # These are intentionally explicit synthetic fixture acceptances, not
    # inferred from name, Hindi verb gender or output actor design.
    req={}
    for i,x in enumerate(batch):
        spec=x["result"]["intent"];req[spec["story_id"]]={}
        for a in spec["actors"]:
            req[spec["story_id"]][a["id"]]={"appearance_policy":"source_native_identity_only",
                         "sex":("male","female","male","female","male")[i],"wardrobe":"modern_neutral"}
    return batch,req

def pairs(proposal):
    return [x for s in proposal["stories"].values()for x in s["bindings"].values()]

class Binding(unittest.TestCase):
    def setUp(self):
        self.batch,self.req=fixture()
    def test_exact_roster(self):
        roster=verified_roster()
        self.assertEqual(set(roster),{F1,F8,M1,M4,M12})
        self.assertEqual(len({r["model_sha256"]for r in roster.values()}),5)
        self.assertTrue(all(r["license"]=="MIT"and r["bones"]==80 for r in roster.values()))
        self.assertEqual({k for k,v in roster.items() if "walk"in v["verified_source_clips"]},{F1,M1,M12})
    def test_five_distinct_actual_sources_identity_only(self):
        p=propose_identity_batch(self.batch,self.req)
        b=pairs(p)
        self.assertEqual(len(b),5)
        self.assertEqual(len({r["source_identity"]["model_sha256"]for r in b}),5)
        self.assertEqual({r["source_identity"]["source_asset"]for r in b},{F1,F8,M1,M4,M12})
        self.assertFalse(p["render_authorized"])
        for record in b:
            self.assertFalse(record["exact_intent_design_match_proven"])
            self.assertFalse(record["native_route_authorized"])
            self.assertTrue(all(x["source_asset"]==record["source_identity"]["source_asset"] and
                                x["model_sha256"]==record["source_identity"]["model_sha256"] and
                                x["animation_sha256"]==record["source_identity"]["animation_sha256"] and
                                not x["native_route_authorized"] for x in record["shots"]))
            self.assertTrue(all(action["held_reasons"] for x in record["shots"] for action in x["actions"]))
        self.assertTrue(validate_identity_proposal(self.batch,self.req,p))
    def test_no_input_mutation_and_permutation_stable(self):
        initial=copy.deepcopy(self.batch);req=copy.deepcopy(self.req)
        p=propose_identity_batch(self.batch,self.req)
        self.assertEqual(self.batch,initial);self.assertEqual(self.req,req)
        self.assertEqual(p,propose_identity_batch(list(reversed(self.batch)),self.req))
    def test_explicit_exact_design_held(self):
        q=copy.deepcopy(self.req);sid=next(iter(q));aid=next(iter(q[sid]))
        q[sid][aid]["appearance_policy"]="exact_intent"
        with self.assertRaisesRegex(CastBindingHold,"no measured source match"):
            propose_identity_batch(self.batch,q)
    def test_unsupported_historic_wardrobe_held(self):
        b,r=fixture(["In a modern woodland, Arin walks. In a wide ancient grassland, Arin waits."])
        with self.assertRaisesRegex(CastBindingHold,"historical actor wardrobe"):
            propose_identity_batch(b,r)
    def test_no_inferred_sex(self):
        b,r=fixture(["In a wide modern woodland, Bina walks forward."])
        sid=next(iter(r));aid=next(iter(r[sid]));r[sid][aid]["sex"]="male";r[sid][aid]["source_asset"]=M1
        p=propose_identity_batch(b,r)
        self.assertEqual(pairs(p)[0]["source_identity"]["source_sex"],"male")
        # The independent request, not a name-based guess, binds source metadata.
        self.assertFalse(p["render_authorized"])
    def test_same_source_requested_twice_held(self):
        b,r=fixture(SCRIPTS[:2])
        for req in r.values():
            val=next(iter(req.values()));val.update(sex="male",source_asset=M1)
        with self.assertRaisesRegex(CastBindingHold,"No complete unique"):
            propose_identity_batch(b,r)
    def test_too_many_requested_male_sources_held(self):
        r=copy.deepcopy(self.req)
        for z in r.values():next(iter(z.values()))["sex"]="male"
        with self.assertRaises(CastBindingHold):propose_identity_batch(self.batch,r)
    def test_reserved_exact_hash_and_exhaustion(self):
        b,r=fixture(SCRIPTS[:1]);q=next(iter(next(iter(r.values())).values()));q["source_asset"]=M1
        old={"source_asset":M1,"model_sha256":verified_roster()[M1]["model_sha256"]}
        with self.assertRaises(CastBindingHold):propose_identity_batch(b,r,prior_reserved=[old])
        with self.assertRaises(CastBindingHold):propose_identity_batch(b,r,prior_reserved=[{**old,"model_sha256":"fake"}])
    def test_unsupported_native_actions_not_faked(self):
        b,r=fixture(SCRIPTS[:1]);v=next(iter(next(iter(r.values())).values()));v.update(sex="female",source_asset=F1)
        p=propose_identity_batch(b,r)
        rows=pairs(p)[0]["shots"]
        self.assertEqual(rows[0]["actions"][0]["source_evidence"],"verified_exact_walk_source_only")
        self.assertEqual(rows[1]["actions"][0]["source_evidence"],"no_generic_standing_idle_or_stop_adapter")
        self.assertEqual(rows[2]["actions"][0]["source_evidence"],"dormant_F01_exact_152_tick_turn_fixture_only")
        self.assertTrue(all(not x["native_route_authorized"]for x in rows))
    def test_mutated_input_held(self):
        for edit in (lambda z:z["result"]["intent"]["actors"][0].update(height_m=1.9),
                     lambda z:z["result"]["intent"]["shots"][0].update(caption="different"),
                     lambda z:z["result"]["compiled"]["shots"][0]["cast"][0].update(actor_id="tampered")):
            b=copy.deepcopy(self.batch);edit(b[0])
            with self.assertRaises(CastBindingHold):propose_identity_batch(b,self.req)
    def test_mutated_output_source_reassignment_held(self):
        p=propose_identity_batch(self.batch,self.req)
        record=pairs(p)[0];record["shots"][-1]["source_asset"]="invented"
        with self.assertRaises(CastBindingHold):validate_identity_proposal(self.batch,self.req,p)
    def test_missing_explicit_acceptance_held(self):
        with self.assertRaises(CastBindingHold):propose_identity_batch(self.batch,{})
    def test_unknown_custom_fields_held(self):
        r=copy.deepcopy(self.req);next(iter(next(iter(r.values())).values()))["hair"]="short"
        with self.assertRaises(CastBindingHold):propose_identity_batch(self.batch,r)
    def test_malformed_source_pins_held(self):
        with tempfile.TemporaryDirectory()as tmp:
            p=Path(tmp)/"rocketbox_pins.json";p.write_text("{}")
            with self.assertRaises(CastBindingHold):verified_roster(Path(tmp))

if __name__=="__main__":unittest.main()
