"""Synthetic text planning tests, not native-render or quality evidence."""
import copy
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from three import script_to_scene_intent as a
from three.procedural_scene_intent import compile_intent

SCRIPTS=[
    "In a vast ancient dense tropical forest called cedar with a tree and a boulder beside a stream in daylight, Arin walks forward for 2 seconds. Then they stop. Arin turns left. Arin walks forward for 3 seconds.",
    "In a wide medieval woodland called grove with a hut and a well at dusk, a guide walks forward. The guide turns right. In a small medieval grassland called field, the guide waits. Back in grove, the guide walks forward.",
    "Ek bade pracheen ghane jungle naam vanpath mein, Nira 3 second aage chalti hai. Phir woh rukti hai. Phir Nira baayen mudti hai. Wapas vanpath mein, Nira aage chalti hai.",
    "In a vast prehistoric mountain valley called stone with a boulder beside a pond under overcast skies, Taro walks. Taro waits. Taro turns left. In a wide prehistoric grassland called plain, Kavi walks forward. Back in stone, Taro walks forward.",
    "In a small early modern grassland called market with a bench and a wooden cart, a merchant waits. Then the merchant walks forward for 3 seconds. Then they turn right. Then they walk for 2 seconds."
]
# Roman sample's last caption cannot revisit current world, use direct contextual continuation.
SCRIPTS[2]=SCRIPTS[2].replace("Wapas vanpath mein, Nira","Phir Nira")

class Adapter(unittest.TestCase):
    def test_five_distinct_scripts(self):
        batch=a.compile_scripts(SCRIPTS)
        self.assertEqual(len(batch),5)
        self.assertEqual(len({x["intent"]["story_id"] for x in batch}),5)
        self.assertEqual(len({x["intent"]["actors"][0]["seed"] for x in batch}),5)
        self.assertEqual(len({x["compiled"]["shots"][0]["cast"][0]["design_sha256"] for x in batch}),5)
        for script,b in zip(SCRIPTS,batch):
            self.assertEqual(compile_intent(b["intent"]),b["compiled"])
            self.assertEqual([s["caption"]for s in b["intent"]["shots"]],a._captions(script))
            self.assertFalse(b["native_render_authorized"])
            self.assertFalse(b["compiled"]["render_authorized"])
            self.assertTrue(all(c["style"]=="realistic" and c["face_detail"]=="fine" for c in b["intent"]["actors"]))
            self.assertEqual(sum(s["ticks"]for s in b["intent"]["shots"]),b["compiled"]["total_ticks"])
    def test_explicit_scene_parameters(self):
        w=a.script_to_intent(SCRIPTS[0])["intent"]["worlds"][0]
        self.assertEqual(w["biome"],"tropical_forest")
        self.assertEqual(w["era"],"ancient")
        self.assertEqual(w["extent_m"],180)
        self.assertEqual(w["distance_m"],5200)
        self.assertGreaterEqual(w["vegetation_cover"],.95)
        self.assertEqual(w["water"],"stream")
        self.assertEqual([o["kind"] for o in w["objects"]],["tree","boulder"])
    def test_world_revisit_preserves_actor_and_clock(self):
        b=a.script_to_intent(SCRIPTS[1]);s=b["compiled"]["shots"]
        self.assertEqual([x["world_id"]for x in s],["grove","grove","field","grove"])
        self.assertEqual([x["world_start_tick"]for x in s],[0,60,0,120])
        self.assertEqual(s[1]["cast"][0]["actions"][0]["end"],s[3]["cast"][0]["actions"][0]["start"])
        self.assertEqual(s[0]["world_sha256"],s[3]["world_sha256"])
        self.assertEqual(len({x["cast"][0]["design_sha256"]for x in s}),1)
        self.assertEqual(s[3]["transition"],"cut")
    def test_clock_poses_and_camera_continuation(self):
        b=a.script_to_intent(SCRIPTS[0]);s=b["compiled"]["shots"]
        self.assertEqual([x["start_tick"]for x in s],[0,60,120,180])
        self.assertEqual([x["end_tick"]for x in s],[60,120,180,270])
        for x,y in zip(s,s[1:]):
            self.assertEqual(x["cast"][0]["actions"][0]["end"],y["cast"][0]["actions"][0]["start"])
        self.assertIn("continuous",{x["transition"]for x in s})
        self.assertAlmostEqual(s[2]["cast"][0]["actions"][0]["end"]["yaw_rad"],math.pi/2)
        self.assertAlmostEqual(s[3]["cast"][0]["actions"][0]["end"]["xz_m"][0],3.45,places=5)
    def test_different_world_cast(self):
        b=a.script_to_intent(SCRIPTS[3]);s=b["compiled"]["shots"]
        self.assertNotEqual(s[0]["cast"][0]["actor_id"],s[3]["cast"][0]["actor_id"])
        self.assertEqual(s[0]["cast"][0]["actor_id"],s[-1]["cast"][0]["actor_id"])
    def test_deterministic(self):
        self.assertEqual(a.script_to_intent(SCRIPTS[0]),a.script_to_intent(SCRIPTS[0]))
    def test_held_unsupported_text(self):
        failures=[
            "In a wide ancient forest, Taro jumps.",
            "In a wide ancient forest, Taro walks to the river.",
            "In a wide ancient forest, a girl walks.",
            "In a wide ancient forest, Taro walks. Then he stops.",
            "In a wide ancient forest, Taro walks. Then Mira walks.",
            "In a wide ancient forest, Taro walks. They fly away.",
            "In a wide ancient forest, Taro walks. In a wide ancient forest, Taro walks.",
            "In a wide ancient forest called grove, Taro walks. Back in other, Taro walks.",
            "In a wide ancient forest called grove, Taro walks. In a wide ancient grassland called field, Mira walks. Back in grove, they wait.",
            "In a wide ancient forest, Taro walks. A hut appears.",
            "In a wide ancient forest with a river, Taro walks.",
            "In a wide ancient forest with a tree and a tree, Taro walks.",
            "In a wide ancient forest, Taro does not walk.",
            "In a wide ancient forest, Taro walks; import random.",
            "Taro walks forward.",
            "In a wide ancient forest, tree walks.",
            "In a wide ancient forest, randomword walks.",
            "In a wide ancient forest, Taro walks. Then they walks.",
            "In a wide ancient forest, a guide walks. In a vast ancient grassland, a guide walks.",
            "In a small ancient forest, Taro walks forward for 10 seconds. Taro walks forward for 10 seconds.",
            "In a wide ancient forest, Taro walks. Taro waits for 20 seconds.",
            "In a wide ancient forest, Taro walks. Taro and Mira walk.",
            "In a wide ancient forest, Taro walks. Taro waits?"
        ]
        for s in failures:
            with self.subTest(script=s),self.assertRaises(ValueError):a.script_to_intent(s)
    def test_repeated_identical_story_held(self):
        with self.assertRaises(ValueError):a.compile_scripts([SCRIPTS[0],SCRIPTS[0]])

if __name__=="__main__":unittest.main()
