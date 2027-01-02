import copy, unittest
from three.script_timing_binding import bind_cue_clock, cap_sha, ms_to_tick, TimingHold, VERSION
from three.script_to_scene_intent import script_to_intent

SCRIPT="In a wide modern woodland called grove, Arin walks forward. Then they stop. Arin turns left. Arin walks forward."
OTHER="In a vast ancient tropical forest called cedar, Nira walks forward for 2 seconds. Then they stop. In a wide ancient grassland called field, Nira waits. Back in cedar, Nira walks."
ROMAN="Ek bade pracheen ghane jungle naam vanpath mein, Nira 3 second aage chalti hai. Phir woh rukti hai. Phir Nira baayen mudti hai."
def timing_for(script,durations):
    src=script_to_intent(script);cues=[];cursor=0
    for shot,n in zip(src["intent"]["shots"],durations):
        cues.append({"shot_id":shot["id"],"caption_sha256":cap_sha(shot["caption"]),"start_ms":cursor,"end_ms":cursor+n});cursor+=n
    return {"version":VERSION,"source_script_sha256":src["source_sha256"],"audio_sha256":"f"*64,"audio_duration_ms":cursor,"cues":cues}
class ClockTests(unittest.TestCase):
    def test_absolute_boundary_and_continuity(self):
        t=timing_for(SCRIPT,[2033,1850,2217,2425]);r=bind_cue_clock(SCRIPT,t)
        self.assertEqual(r["compiled"]["total_ticks"],ms_to_tick(t["audio_duration_ms"]))
        old=script_to_intent(SCRIPT)["intent"]
        for i,(a,b) in enumerate(zip(old["shots"],r["intent"]["shots"])):
            self.assertEqual(a["caption"],b["caption"]);self.assertEqual(a["camera"],b["camera"])
            self.assertEqual(a["cast"][0]["actions"][0]["start"],b["cast"][0]["actions"][0]["start"])
            self.assertEqual(a["cast"][0]["actions"][0]["end"],b["cast"][0]["actions"][0]["end"])
            self.assertEqual(r["cue_clock"][i]["end_tick"]-r["cue_clock"][i]["start_tick"],b["ticks"])
        self.assertFalse(r["native_render_authorized"]);self.assertFalse(r["actual_audio_or_asr_verified"])
    def test_multiworld_clock_and_duration(self):
        r=bind_cue_clock(OTHER,timing_for(OTHER,[2000,2340,1800,2500]))
        rows=r["compiled"]["shots"]
        self.assertEqual(rows[0]["world_id"],rows[-1]["world_id"])
        self.assertEqual(rows[-1]["world_start_tick"],rows[1]["world_end_tick"])
        self.assertEqual(rows[1]["cast"][0]["actions"][0]["end"],rows[-1]["cast"][0]["actions"][0]["start"])
    def test_roman_explicit_duration_and_mismatch(self):
        t=timing_for(ROMAN,[3000,1920,1900]);r=bind_cue_clock(ROMAN,t);self.assertEqual(r["intent"]["shots"][0]["ticks"],90)
        with self.assertRaises(TimingHold):bind_cue_clock(ROMAN,timing_for(ROMAN,[2200,1920,1900]))
    def test_explicit_english_mismatch(self):
        with self.assertRaises(TimingHold):bind_cue_clock(OTHER,timing_for(OTHER,[1550,2300,1800,2500]))
    def test_short_or_long_motion_hold(self):
        for n in (170,12000):
            with self.subTest(n=n),self.assertRaises(TimingHold):bind_cue_clock(SCRIPT,timing_for(SCRIPT,[n,2000,2000,2000]))
    def test_gap_overlap_caption_and_source_hold(self):
        t=timing_for(SCRIPT,[2000,2000,2000,2000])
        mutations=[lambda a:a["cues"][1].update(start_ms=2100),
                   lambda a:a["cues"][1].update(start_ms=1900),
                   lambda a:a["cues"][2].update(caption_sha256="a"*64),
                   lambda a:a.update(source_script_sha256="b"*64),
                   lambda a:a.update(audio_sha256="bad"),
                   lambda a:a.update(audio_duration_ms=a["audio_duration_ms"]+1),
                   lambda a:a["cues"].pop()]
        for f in mutations:
            x=copy.deepcopy(t);f(x)
            with self.assertRaises(TimingHold):bind_cue_clock(SCRIPT,x)
    def test_deterministic_and_no_input_mutation(self):
        t=timing_for(SCRIPT,[2000,2000,2000,2000]);old=copy.deepcopy(t)
        self.assertEqual(bind_cue_clock(SCRIPT,t),bind_cue_clock(SCRIPT,t));self.assertEqual(t,old)
if __name__=="__main__":unittest.main()
