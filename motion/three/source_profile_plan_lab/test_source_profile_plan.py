import copy
import unittest
from pathlib import Path
from three import script_to_scene_intent as parser
from three.source_profile_plan_lab import source_profile_plan as p
ROOT=Path(__file__).resolve().parents[1]

def item(s,sex="any",**extras):
    actors=parser.script_to_intent(s)["compiled"]["actors"]
    return {"script":s,"constraints":{a:{"sex":sex,"age_category":"adult","wardrobe_scope":"modern_neutral",**extras} for a in actors}}

SCRIPTS=[
"In a wide modern woodland called ash, Arun walks forward for 2 seconds. Arun walks forward for 2 seconds.",
"In a wide modern tropical forest called riverwood, Mira walks forward. Mira walks forward.",
"In a wide modern mountain valley called ridge, David walks forward. In a wide modern grassland called plain, David walks forward. Back in ridge, David walks forward.",
"In a wide modern tropical highland valley called sunridge, Rohan walks forward."
]
class SourceProfile(unittest.TestCase):
    def test_pinned_protected(self):
        roster,protected=p.verified_sources(ROOT)
        self.assertEqual(len(roster),4)
        self.assertEqual(len({x["model_sha256"] for x in protected}),4)
        self.assertEqual(len({x["legacy_design_sha256"] for x in protected}),4)
        self.assertNotIn("Female_Adult_08",roster)
    def test_new_independent_profiles_test_only(self):
        items=[item(s,sex) for s,sex in zip(SCRIPTS,["male","female","male","male"])]
        roster,_=p.verified_sources(ROOT)
        plans=p._assemble(items,roster,[],mode="synthetic_test_only")
        self.assertEqual(len(plans),4)
        self.assertEqual(len({next(iter(x["actors"].values()))["source_asset"] for x in plans}),4)
        for x,it in zip(plans,items):
            raw=parser.script_to_intent(it["script"])["compiled"]
            self.assertEqual(x["worlds"],raw["worlds"])
            self.assertEqual(x["total_ticks"],raw["total_ticks"])
            for actual,old in zip(x["shots"],raw["shots"]):
                self.assertEqual({k:v for k,v in actual.items() if k!="cast"},{k:v for k,v in old.items() if k!="cast"})
                for t,o in zip(actual["cast"],old["cast"]):
                    self.assertEqual(t["actions"],o["actions"])
                    self.assertNotIn("design_sha256",t)
                    self.assertEqual(t["source_profile_sha256"],p.digest(x["actors"][t["actor_id"]]))
            self.assertFalse(x["render_authorized"])
            self.assertTrue(all("hair" not in a for a in x["actors"].values()))
        self.assertEqual(plans,p._assemble(items,roster,[],mode="synthetic_test_only"))
    def test_live_exhausted_and_no_opt_in(self):
        it=item(SCRIPTS[0])
        with self.assertRaises(p.ProfileHold):p.plan_new_scripts([it],ROOT)
        with self.assertRaisesRegex(p.ProfileHold,"unique"):
            p.plan_new_scripts([it],ROOT,source_native_opt_in=True)
    def test_bad_input_constraints(self):
        r,_=p.verified_sources(ROOT)
        bad=[item(SCRIPTS[0],hair="short"),item(SCRIPTS[0],age_category="child"),item(SCRIPTS[0],wardrobe_scope="ancient"),item(SCRIPTS[0],source_asset="Female_Adult_08"),item(SCRIPTS[0],"female",source_asset="Male_Adult_01"),item(SCRIPTS[0].replace("modern","ancient")),item(SCRIPTS[0].replace("Arun walks forward for 2 seconds.","Arun waits.",1)),item(SCRIPTS[0].replace("Arun walks forward for 2 seconds.","Arun turns left.",1)),item(SCRIPTS[0].replace("woodland called ash","woodland called ash beside a stream"))]
        for it in bad:
            with self.subTest(it=it),self.assertRaises(p.ProfileHold):
                p._assemble([it],r,[],mode="synthetic_test_only")
    def test_protected_ledger_and_replay(self):
        ledger=p.initial_ledger(ROOT)
        h=p.digest(ledger)
        bad=copy.deepcopy(ledger);bad["protected"].pop()
        with self.assertRaises(p.ProfileHold):
            p.plan_new_scripts([item(SCRIPTS[0])],ROOT,source_native_opt_in=True,ledger=bad,expected_ledger_sha256=p.digest(bad))
        with self.assertRaises(p.ProfileHold):
            p.plan_new_scripts([item(SCRIPTS[0])],ROOT,source_native_opt_in=True,ledger=ledger,expected_ledger_sha256="x")
        with self.assertRaises(p.ProfileHold):
            p.replay_reserved_plan(item(SCRIPTS[0]),ROOT,source_native_opt_in=True,ledger=ledger,expected_ledger_sha256=h)
        fake=copy.deepcopy(ledger);fake["batch_id"]="synthetic"
        with self.assertRaises(p.ProfileHold):
            p.plan_new_scripts([item(SCRIPTS[0])],ROOT,source_native_opt_in=True,ledger=fake,expected_ledger_sha256=p.digest(fake))
    def test_tampered_evidence_rejected(self):
        from tempfile import TemporaryDirectory
        import shutil
        with TemporaryDirectory() as td:
            base=Path(td)
            for file in p.PINS:
                dest=base/file;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/file,dest)
            for folder,receipt,*_ in p.PROTECTED:
                for filename in ("proposal.json",receipt):
                    dest=base/folder/filename;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/folder/filename,dest)
            self.assertEqual(p.verified_sources(ROOT),p.verified_sources(base))
            folder,receipt,*_=p.PROTECTED[-1]
            f=base/folder/receipt;f.write_bytes(f.read_bytes()+b" ")
            with self.assertRaisesRegex(p.ProfileHold,"Changed exact source evidence"):
                p.verified_sources(base)
    def test_live_fails_closed_on_fake_journal(self):
        ledger=p.initial_ledger(ROOT)
        ledger["journal"]=[{"items":[item(SCRIPTS[0])],"plans_sha256":"a"*64}]
        with self.assertRaises(p.ProfileHold):
            p.replay_reserved_plan(item(SCRIPTS[0]),ROOT,source_native_opt_in=True,ledger=ledger,expected_ledger_sha256=p.digest(ledger))
    def test_hinglish_conflict(self):
        s="Ek bade aadhunik jungle naam vanpath mein, Nira 3 second aage chalti hai. Phir Nira aage chalti hai."
        r,_=p.verified_sources(ROOT)
        i=item(s,"male")
        with self.assertRaises(p.ProfileHold):p._assemble([i],r,[],mode="synthetic_test_only")
