"""Opt-in exact-source identity reservation for bounded scripted scene intents.

This bridge does NOT fit model appearance, animate, route, or render. The
existing synthetic actor design is immutable and the verified Rocketbox modern
wardrobe is fixed. Strict design matching is held where no measured source
metadata exists. Identity-only reservation requires separately explicit
source-native appearance acceptance; it is never an automatic substitution.
"""
from __future__ import annotations
from copy import deepcopy
from hashlib import sha256
import json,re
from pathlib import Path
from .script_to_scene_intent import script_to_intent
from .procedural_scene_intent import compile_batch

VERSION="script-cast-source-reservation-v1"
ROOT=Path(__file__).resolve().parent
SOURCE_PINS={
    "procedural_scene_intent.py":"442bb720d6ec3485c25ba960e629e6aee914c5e4ac06f52ac05ed33704102504",
    "script_to_scene_intent.py":"342a9f97652aaf3663b81550a378693c83df6649deefc2c6b7eabee9ac05b2c7",
    "rocketbox_pins.json":"328457c9bfbe4199fa2bb58f097c493a45046442c2d34c3de865b08bc02e4642",
    "rocketbox_cast.mjs":"016e0adeff7c6d995065949f5e60a04829e96a335c278c4c4781908976232ec1",
    "rocketbox_walk_provenance.json":"d1e19fb30dd16be69d7d76bc40b2177c3a005baaf351583eb3930fa43072a830",
    "rocketbox_door_provenance.json":"7c269799e00b37e2d694326d1ec7d1957c0de407f4146e4d6e0891c029aa2cb6",
    "rocketbox_prop_provenance.json":"a933b712ba2bf93271b791a2e7879d310e56b90417d147b78bc51f4e97e546e3",
    "notice/MICROSOFT-ROCKETBOX-MIT.md":"17474e386e0b9e1a700cc3d06b2b0882a2c376d9c6b49c7f8274409b8f8d2352",
    "notice/ROCKETBOX-THREEJS-MIT.md":"5d7e8299f1815672b173d74b78bee2798a5a6d4ea553a873c786590b3268b43c",
    "notice/ROCKETBOX-CREDITS.md":"05fc20126f73a3e03b963d53265854d0675213a65f02608d100cdcc1888f9d32",
    "FEMALE_APPROACH_NATIVE_PROOF.md":"ba21c94d0590c0ba1558554328b2edd7f2db71df7c268fb3b8203a57555ef122",
}
# Pin only the verified roster paragraph, not unrelated future additions to
# QUALITY_LAB.md. Upstream repository archive/asset hashes stay in the pins.
ROSTER_PARAGRAPH_SHA="9e1323e08d7224af3cc869ce7322c5c122ae5f73eb4e9f45be8c26618e5400e1"
ROSTER={"Female_Adult_01","Female_Adult_08","Male_Adult_01","Male_Adult_04","Male_Adult_12"}
UNKNOWN_DESIGN=("body","height_m","age_band","palette","hair","face_detail","seed")
WALK_MODELS={"Female_Adult_01","Male_Adult_01","Male_Adult_12"}

class CastBindingHold(ValueError):pass

def _require(ok,msg):
    if not ok:raise CastBindingHold(msg)
def _digest(v):return sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def _shape(row,required,optional=()):
    return type(row)is dict and set(required)<=set(row)<=set(required)|set(optional)
def _read(root,name):
    p=root/name
    _require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root.resolve()),"Missing/escaped source evidence "+name)
    return p.read_bytes()

def verified_roster(root=ROOT):
    """Check committed provenance bytes; does not re-download or render assets."""
    for name,h in SOURCE_PINS.items():
        _require(sha256(_read(root,name)).hexdigest()==h,"Changed exact cast evidence "+name)
    lines=_read(root,"QUALITY_LAB.md").decode().splitlines()
    exact=[x for x in lines if x.startswith("Verified Rocketbox adult cast:")]
    _require(len(exact)==1 and sha256(exact[0].encode()).hexdigest()==ROSTER_PARAGRAPH_SHA,"Changed verified five-source native roster evidence")
    p=json.loads(_read(root,"rocketbox_pins.json"))
    src=p["source"]
    _require(src["license"]=="MIT" and src["upstreamLicenseSha256"]==SOURCE_PINS["notice/MICROSOFT-ROCKETBOX-MIT.md"]
             and src["loaderLicenseSha256"]==SOURCE_PINS["notice/ROCKETBOX-THREEJS-MIT.md"],"Source license mismatch")
    _require(set(p["models"])==ROSTER and set(p["approvedPairs"])==ROSTER,"Changed approved model roster")
    walk=json.loads(_read(root,"rocketbox_walk_provenance.json"))
    _require(walk["proof"]["status"]=="PASS" and set(walk["models"])==WALK_MODELS,"Changed verified walk source roster")
    result={}
    for model in sorted(ROSTER):
        m=p["models"][model];a=p["animations"][m["sex"]]
        _require(m["license"]==a["license"]=="MIT" and m["bones"]==80 and m["sex"]in {"female","male"} and
                 m["file"]==model+".mid.glb" and all(re.fullmatch(r"[a-f0-9]{64}",r["sha256"])for r in (m,a)),
                 "Invalid source model/rig pin")
        if model in WALK_MODELS:
            _require(m==walk["models"][model] and a==walk["animationPins"][m["sex"]],"Walk model/animation pin mismatch")
        # Modern neutral is the existing native contract's accepted wardrobe,
        # not a measured outfit/hair/height match for generated profile values.
        result[model]={"source_asset":model,"model_file":m["file"],"model_sha256":m["sha256"],
                       "model_bytes":m["bytes"],"triangles":m["triangles"],"vertices":m["vertices"],
                       "bones":m["bones"],"textures":m["textures"],"source_sex":m["sex"],"wardrobe_scope":"modern_neutral",
                       "animation_file":a["file"],"animation_sha256":a["sha256"],"animation_rig":a["rig"],
                       "license":"MIT","verified_source_clips":sorted(p["approvedPairs"][model]),
                       "source_commit":src["commit"],"upstream_commit":src["upstreamCommit"],
                       "observed_metadata_scope":"previous verified real adult source model, immutable native appearance"}
    _require(len({r["model_sha256"]for r in result.values()})==5,"Roster source identity collision")
    return result

def _checked_script(item):
    # Re-derive exact input so a caller cannot smuggle a changed caption,
    # source ID or unsupported appearance requirement into precompiled intent.
    _require(_shape(item,("script","result")),"Expected original script and script_to_intent result")
    supplied=item["result"]
    _require(type(supplied)is dict and type(supplied.get("intent"))is dict,"Missing explicit script intent")
    sid=supplied["intent"].get("story_id")
    fresh=script_to_intent(item["script"],story_id=sid)
    _require(fresh==supplied,"Script/intent/compiled actor or caption was changed")
    return fresh

def _requests(intent,requirements):
    _require(type(requirements)is dict and set(requirements)=={a["id"]for a in intent["actors"]},"Explicit one requirement per actor")
    result={}
    for actor in intent["actors"]:
        aid=actor["id"];req=requirements[aid]
        _require(_shape(req,("appearance_policy","sex","wardrobe"),("source_asset",)),"Invalid actor source request fields")
        policy=req["appearance_policy"]
        _require(policy in ("exact_intent","source_native_identity_only"),"Unknown appearance policy")
        if policy=="exact_intent":
            raise CastBindingHold("Exact authored design has no measured source match: "+", ".join(UNKNOWN_DESIGN))
        _require(req["sex"]in ("any","male","female"),"Invalid explicitly approved sex constraint")
        _require(req["wardrobe"]=="modern_neutral","No verified historical/custom wardrobe mapping")
        _require(req.get("source_asset")is None or type(req["source_asset"])is str and req["source_asset"]in ROSTER,
                 "Unverified explicit source asset")
        appearances=[s for s in intent["shots"] if any(t["actor_id"]==aid for t in s["cast"])]
        worlds={w["id"]:w for w in intent["worlds"]}
        _require(all(worlds[s["world_id"]]["era"]=="modern"for s in appearances),
                 "Verified sources are modern-neutral only; historical actor wardrobe held")
        result[aid]=deepcopy(req)
    return result

def _reserved(values,roster):
    _require(type(values)is list and len(values)<=5,"Prior source reservation ledger must be a bounded list")
    found=set()
    for r in values:
        _require(_shape(r,("source_asset","model_sha256")) and type(r["source_asset"])is str and r["source_asset"]in roster,
                 "Unknown prior reserved source")
        asset=r["source_asset"]
        _require(asset not in found and roster[asset]["model_sha256"]==r["model_sha256"],"Duplicate/tampered prior source reservation")
        found.add(asset)
    return found

def _allocate(options,roster,reserved):
    order=sorted(options,key=lambda k:(len(options[k]),k))
    used=set(reserved);hashes={roster[x]["model_sha256"]for x in used};assignment={}
    def rec(index):
        if index==len(order):return True
        key=order[index]
        for asset in options[key]:
            h=roster[asset]["model_sha256"]
            if asset in used or h in hashes:continue
            used.add(asset);hashes.add(h);assignment[key]=asset
            if rec(index+1):return True
            del assignment[key];used.remove(asset);hashes.remove(h)
        return False
    _require(rec(0),"No complete unique exact source identity assignment")
    return assignment

def _action_obligations(intent,aid,source):
    worlds={w["id"]:w for w in intent["worlds"]};rows=[]
    model=source["source_asset"]
    for s in intent["shots"]:
        for t in s["cast"]:
            if t["actor_id"]!=aid:continue
            world=worlds[s["world_id"]]
            actions=[]
            for action in t["actions"]:
                kind=action["kind"];reasons=[]
                if kind=="walk":
                    evidence="verified_exact_walk_source_only" if model in WALK_MODELS else "no_verified_walk_source_for_asset"
                    if model not in WALK_MODELS:reasons.append("missing_compatible_walk_source")
                    if world["biome"]!="temperate_forest" or world["sky"]!="day" or world["water"]!="none":
                        reasons.append("existing_walk_route_is_dry_level_daylight_woodland_only")
                    reasons.append("procedural_path_speed_and_ticks_not_bound_to_authored_root_motion")
                elif kind=="idle":
                    evidence="no_generic_standing_idle_or_stop_adapter"
                    reasons.append("stop_or_idle_pose_transition_has_no_verified_source_binding")
                else:
                    evidence="dormant_F01_exact_152_tick_turn_fixture_only" if model=="Female_Adult_01" else "no_general_turn_source_for_asset"
                    reasons.append("fixed_F01_approach_stop_turn_is_not_reusable_arbitrary_actor_world_clock")
                reasons.extend(("actual_persistent_world_and_actor_pose_transition_required",
                                "native_ground_support_collision_and_camera_visibility_required"))
                actions.append({"kind":kind,"ticks":action["ticks"],"source_evidence":evidence,"held_reasons":reasons})
            rows.append({"shot_id":s["id"],"world_id":s["world_id"],"actor_id":aid,
                         "source_asset":model,"model_sha256":source["model_sha256"],
                         "animation_sha256":source["animation_sha256"],"actions":actions,
                         "native_route_authorized":False})
    return rows

def propose_identity_batch(stories,requirements,*,prior_reserved=None,root=ROOT):
    """Reserve exact *identity candidates*, not compatible animation/render plans.

    stories: list of up to five {'script': original, 'result': script_to_intent(...)}.
    requirements: {story_id: {actor_id: {'appearance_policy':
      'source_native_identity_only', 'sex':'any'|'male'|'female',
      'wardrobe':'modern_neutral', optional 'source_asset':verified ID}}}.
    The caller must have explicitly accepted fixed source-native appearance.
    Strict authored appearance is held, never auto-downgraded. Source-native
    reservation leaves all native action/continuity obligations held.
    """
    _require(type(stories)is list and 1<=len(stories)<=5,"Expected 1–5 explicit script results")
    roster=verified_roster(root)
    checked=[_checked_script(item) for item in stories]
    intents=[x["intent"]for x in checked]
    compile_batch(intents)
    story_ids={x["story_id"]for x in intents}
    _require(type(requirements)is dict and set(requirements)==story_ids,"Missing/extra source requirements by story")
    prior=deepcopy([] if prior_reserved is None else prior_reserved)
    reserved=_reserved(prior,roster)
    total=sum(len(x["actors"])for x in intents)
    _require(total+len(reserved)<=5,"Verified five-model roster capacity exceeded")
    options={};request_by_key={}
    for intent in intents:
        sid=intent["story_id"];rr=_requests(intent,requirements[sid])
        for aid,req in rr.items():
            key=(sid,aid);request_by_key[key]=req
            choices=[k for k,r in roster.items()if k not in reserved and
                     (req["sex"]=="any"or r["source_sex"]==req["sex"]) and
                     (req.get("source_asset")is None or k==req["source_asset"])]
            _require(choices,"No compatible unique source identity for declared constraint")
            # Prefer a known walk-source candidate if the actor has walk
            # intents. Never silently recast because a later action is unsupported.
            # This preference does NOT promise source timing or complete action support.
            walk=any(a["kind"]=="walk" for s in intent["shots"] for t in s["cast"] if t["actor_id"]==aid for a in t["actions"])
            options[key]=sorted(choices,key=lambda k:(walk and k not in WALK_MODELS,k))
    allocated=_allocate(options,roster,reserved)
    result={}
    for item in sorted(checked,key=lambda x:x["intent"]["story_id"]):
        intent=item["intent"];sid=intent["story_id"];bindings={}
        for actor in intent["actors"]:
            aid=actor["id"];source=roster[allocated[(sid,aid)]]
            bindings[aid]={"actor_id":aid,"requested_design_sha256":_digest(actor),
                 "source_native_appearance_acceptance":request_by_key[(sid,aid)],
                 "exact_intent_design_match_proven":False,"unmeasured_design_fields":list(UNKNOWN_DESIGN),
                 "source_identity":deepcopy(source),
                 "shots":_action_obligations(intent,aid,source),"native_route_authorized":False}
        result[sid]={"script_sha256":item["source_sha256"],"intent_sha256":_digest(intent),
                     "compiled_plan_sha256":_digest(item["compiled"]), "bindings":bindings,
                     "status":"identity_candidates_reserved_native_action_review_held"}
    payload={"version":VERSION,"source_pins_sha256":_digest(SOURCE_PINS),
             "prior_reserved":sorted(prior,key=lambda x:x["source_asset"]),"stories":result,
             "status":"identity_candidates_reserved_native_action_review_held","render_authorized":False}
    return {**payload,"reservation_sha256":_digest(payload)}

def validate_identity_proposal(stories,requirements,proposal,*,prior_reserved=None,root=ROOT):
    """Rebuild exact deterministic reservation; detects source/shot/ledger tampering."""
    fresh=propose_identity_batch(stories,requirements,prior_reserved=prior_reserved,root=root)
    _require(fresh==proposal,"Changed source identity reservation or per-shot source assignment")
    return True
