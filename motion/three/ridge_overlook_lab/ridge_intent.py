"""Opt-in terrain-first ridge overlook contract, separate from pinned v1."""
from hashlib import sha256
import re
from ..script_to_scene_intent import script_to_intent, _captions, _hash
from ..procedural_scene_intent import compile_intent

PREFIX=r"^In a wide modern tropical ridge overlook called ([a-z][a-z0-9-]{0,30}), "
def bind_ridge_intent(script,*,lab_only=False):
    if lab_only is not True:raise ValueError("Dormant ridge lab only")
    captions=_captions(script)
    if not re.match(PREFIX,captions[0]):raise ValueError("Explicit ridge overlook caption required")
    sid="story-"+_hash(script)[:24]
    normalized=re.sub(PREFIX,r"In a wide modern tropical highland valley called \1, ",captions[0],count=1)
    parsed=script_to_intent("\n".join([normalized,*captions[1:]]),story_id=sid)
    intent=parsed["intent"]
    if len(intent["worlds"])!=1 or len(intent["actors"])!=1 or len(intent["shots"])>3:
        raise ValueError("One world/actor, up to three walking captions only")
    w=intent["worlds"][0]
    for sh,caption in zip(intent["shots"],captions,strict=True):
        if any(a["kind"]!="walk" for c in sh["cast"] for a in c["actions"]):raise ValueError("Ridge route only verifies planned straight walking")
        sh["caption"]=caption
    if any(abs(v)>8 for sh in intent["shots"] for c in sh["cast"] for a in c["actions"] for v in a["end"]["xz_m"]):raise ValueError("Planned route leaves safe crest apron")
    return {"version":"ridge-overlook-intent-lab-v1","script_sha256":sha256(script.encode()).hexdigest(),
            "terrain_profile":"tropical_ridge_overlook_v1","intent":intent,"compiled":compile_intent(intent),
            "render_authorized":False,"visual_verified":False}
