"""Data-only tests. No new texture generation, renderer, or assets."""
from pathlib import Path
import json, hashlib, os, shutil, sys, tempfile, unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import plan_history as plan
import prepare_materials as material
from source_guard import verify_sources, expected_materials, new_output_directory, sha

class HistoryDataTests(unittest.TestCase):
    def test_verified_pinned_sources(self):
        m=verify_sources()
        self.assertEqual(m["sources"]["sketch3d"]["license"],"MIT")
        self.assertEqual(m["sources"]["medieval"]["license"],"CC0-1.0")
        self.assertEqual(len(m["files"]),6)
    def test_deterministic_five_scene_plans(self):
        fingerprints=[]
        for seed in range(2137,2142):
            first=plan.make(seed)
            again=plan.make(seed)
            self.assertEqual(first,again)
            self.assertGreaterEqual(first["plotsCount"],12)
            self.assertGreater(first["minFootprintRoadClearance"],.7)
            self.assertTrue(first["roads"])
            self.assertTrue(first["plaza"])
            fingerprints.append(hashlib.sha256(json.dumps(first).encode()).hexdigest())
        self.assertEqual(len(set(fingerprints)),5)
        self.assertEqual(fingerprints[0],"2efab025f304608ed1fde63ab39bef64cf350ca9b07048378b00b95adca52c6a")
    def test_invalid_seed_fail(self):
        for seed in (-1,2**32,True,1.5,"1",None):
            with self.assertRaises(ValueError): plan.make(seed)
    def test_manifest_and_source_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            copy=Path(d)/"copy";shutil.copytree(ROOT,copy)
            path=copy/"upstream/medieval_textures/vk_tex.py"
            before=path.read_bytes();path.write_bytes(before+b"\n# changed")
            with self.assertRaises(ValueError): verify_sources(copy)
            path.write_bytes(before);verify_sources(copy)
            manifest=copy/"source_manifest.json";manifest.write_text("{}")
            with self.assertRaises(ValueError): verify_sources(copy)
            expected=copy/"material_expected_manifest.json";expected.write_text("{}")
            with self.assertRaises(ValueError): expected_materials(copy)
    def test_cli_boundaries_and_failure_no_partial(self):
        with tempfile.TemporaryDirectory() as d:
            before=Path.cwd();os.chdir(d)
            try:
                with self.assertRaises(ValueError): plan.main(["--seed","-1","--out","bad"])
                self.assertFalse(Path("bad").exists())
                with self.assertRaises(ValueError):
                    with patch.object(plan,"make",side_effect=ValueError("planned error")):
                        plan.main(["--seed","2137","--out","partial"])
                self.assertFalse(Path("partial").exists())
                self.assertFalse(list(Path(".").glob(".history-plan-*")))
                plan.main(["--seed","2137","--out","good"])
                p=Path("good/plan-2137.json")
                self.assertEqual(sha(p),"2efab025f304608ed1fde63ab39bef64cf350ca9b07048378b00b95adca52c6a")
                with self.assertRaises(ValueError): plan.main(["--out","good"])
                with self.assertRaises(ValueError): new_output_directory(Path("../escape"))
                with self.assertRaises(ValueError): material.generate(Path("good"))
            finally: os.chdir(before)
    def test_material_expected_inventory_and_prior_proof(self):
        meta=expected_materials()
        self.assertEqual(meta["license"],"CC0-1.0")
        self.assertEqual(len(meta["output"]),45)
        for name,h in meta["output"].items():
            self.assertRegex(name,r"^T_VK_[A-Za-z]+_(BC|N|H|R|AO)\.png$")
            self.assertRegex(h,r"^[0-9a-f]{64}$")
        # Optional check of *already generated* artifacts; deliberately not a generator invocation.
        proof=os.environ.get("HISTORY_PRIOR_MAP_PROOF")
        if proof:
            from PIL import Image
            directory=Path(proof)
            self.assertEqual(json.loads((directory/"meta.json").read_text()),meta)
            self.assertEqual({p.name for p in directory.glob("*.png")},set(meta["output"]))
            for name,digest in meta["output"].items():
                path=directory/name
                self.assertEqual(sha(path),digest)
                with Image.open(path) as im:
                    self.assertEqual(im.size,(512,512));im.verify()

if __name__=="__main__":unittest.main()
