"""Opt-in measured-caption timing contract for script-derived procedural intent.

No ASR, audio generation, renderer, or native animation/route authorization.
Caller supplies exact cue windows and an audio SHA; this module checks their
binding and clock structure, never claims the cue timestamps were observed.
"""
from __future__ import annotations
from copy import deepcopy
from hashlib import sha256
import json
import math
import re
from .script_to_scene_intent import script_to_intent
from .procedural_scene_intent import compile_intent, FPS, MAX_TICKS

VERSION="script-intent-cue-clock-v1"
HEX=re.compile(r"[0-9a-f]{64}\Z")
EXPLICIT_SECONDS=re.compile(r"(?:\bfor ([1-9]|10) seconds?\b|\b([1-9]|10) second (?=(?:aage )?(?:chalta|chalti|rukta|rukti|khada|khadi|baayen|baaye|dayen|daaye|mudta|mudti)))",re.I)

class TimingHold(ValueError):pass
def require(ok,msg):
    if not ok:raise TimingHold(msg)
def cap_sha(text):return sha256(text.encode("utf-8")).hexdigest()
def digest(obj):return sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def ms_to_tick(ms):
    require(type(ms)is int and 0<=ms<=MAX_TICKS*1000//FPS+500,"Invalid integer millisecond boundary")
    # One absolute round-half-up clock, not individual rounded durations.
    return (ms*FPS+500)//1000

def _explicit_ticks(caption):
    found=list(EXPLICIT_SECONDS.finditer(caption))
    require(len(found)<=1,"Ambiguous explicit timing")
    if not found:return None
    return int(found[0].group(1) or found[0].group(2))*FPS

def _motion_gate(shot,ticks):
    # Preserve positions, identities, world initialization and camera
    # transforms. Only approved duration changes, within bounded speeds.
    for track in shot["cast"]:
        require(len(track["actions"])==1,"Multi-action timing requires an explicit subcue track")
        action=track["actions"][0];secs=ticks/FPS
        d=math.dist(action["start"]["xz_m"],action["end"]["xz_m"])
        a,b=action["start"]["yaw_rad"],action["end"]["yaw_rad"]
        angle=abs(math.atan2(math.sin(a-b),math.cos(a-b)))
        if action["kind"]=="walk":
            require(.35<=d/secs<=2.2,"Measured cue implies unsupported walk speed")
        elif action["kind"]=="turn":
            require(.20<=angle/secs<=2.5,"Measured cue implies unsupported turn speed")
        action["ticks"]=ticks
    camera=shot["camera"]
    travel=math.dist(camera["start_m"],camera["end_m"])
    require(travel/(ticks/FPS)<=3.0,"Measured cue implies excessive planned camera speed")
    shot["ticks"]=ticks

def bind_cue_clock(script, timing, *, story_id=None):
    """Retiming validated shot intent without rewriting source script/captions.

    timing: {version, source_script_sha256, audio_sha256, audio_duration_ms,
    cues:[{shot_id, caption_sha256, start_ms, end_ms}, ...]}.
    Callers must obtain trustworthy cue timing from actual audio independently.
    A digest and structural integrity check is not proof of measured audio/ASR.
    """
    original=script_to_intent(script,story_id=story_id)
    require(type(timing)is dict and set(timing)=={"version","source_script_sha256","audio_sha256","audio_duration_ms","cues"},"Invalid cue timing contract")
    require(timing["version"]==VERSION,"Unsupported cue timing version")
    require(timing["source_script_sha256"]==original["source_sha256"],"Timing belongs to another script")
    require(type(timing["audio_sha256"])is str and HEX.fullmatch(timing["audio_sha256"]),"Exact audio SHA-256 required")
    total_ms=timing["audio_duration_ms"];total_ticks=ms_to_tick(total_ms)
    require(0<total_ticks<=MAX_TICKS,"Unsupported total cue clock")
    spec=deepcopy(original["intent"])
    cues=timing["cues"]
    require(type(cues)is list and len(cues)==len(spec["shots"]),"Need exact one cue per original shot")
    prior_ms=0;prior_ticks=0;rows=[]
    for shot,cue in zip(spec["shots"],cues):
        require(type(cue)is dict and set(cue)=={"shot_id","caption_sha256","start_ms","end_ms"},"Invalid cue row")
        require(cue["shot_id"]==shot["id"] and cue["caption_sha256"]==cap_sha(shot["caption"]),"Cue identity/caption binding mismatch")
        s,e=cue["start_ms"],cue["end_ms"]
        q0,q1=ms_to_tick(s),ms_to_tick(e)
        require(s==prior_ms and q0==prior_ticks and e>s and e<=total_ms,"Cue gap/overlap or out of audio bounds")
        n=q1-q0
        require(n>=1,"Cue collapses at 30 FPS")
        target=_explicit_ticks(shot["caption"])
        if target is not None:
            require(abs(n-target)<=1,"Measured cue conflicts with explicit script action duration")
        _motion_gate(shot,n)
        rows.append({"shot_id":shot["id"],"caption_sha256":cue["caption_sha256"],"start_ms":s,"end_ms":e,"start_tick":q0,"end_tick":q1})
        prior_ms=e;prior_ticks=q1
    require(prior_ms==total_ms and prior_ticks==total_ticks,"Original audio clock not completely covered")
    compiled=compile_intent(spec)
    require(compiled["total_ticks"]==total_ticks,"Cue and procedural clocks differ")
    return {"version":VERSION,"original_source_sha256":original["source_sha256"],"original_intent_sha256":digest(original["intent"]),
            "audio_sha256":timing["audio_sha256"],"timing_sha256":digest(timing),"cue_clock":rows,"audio_duration_ms":total_ms,
            "intent":spec,"compiled":compiled,"status":"cue_clock_structurally_bound_actual_audio_review_required",
            "actual_audio_or_asr_verified":False,"native_render_authorized":False}
