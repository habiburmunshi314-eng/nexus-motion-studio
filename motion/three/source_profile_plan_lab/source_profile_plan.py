"""Dormant source-aware profile planner. No downloads, native routes or render."""
from __future__ import annotations
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re

from ..script_to_scene_intent import script_to_intent

VERSION="source-aware-native-profile-plan-v1"
BATCH="nexus-source-proof-20270102"
ROOT=Path(__file__).resolve().parents[1]
PINS={
"script_to_scene_intent.py":"ff556a39266816a0b3bf3441e2629ab2e9659a09757b3d5b5f931ff8cb929370",
"procedural_scene_intent.py":"442bb720d6ec3485c25ba960e629e6aee914c5e4ac06f52ac05ed33704102504",
"script_cast_binding.py":"2a69a282cc8843c240bf8afb1566d277f0b66f938cd3f279c1119a6400c7f0d0",
"rocketbox_pins.json":"328457c9bfbe4199fa2bb58f097c493a45046442c2d34c3de865b08bc02e4642",
"rocketbox_walk_provenance.json":"d1e19fb30dd16be69d7d76bc40b2177c3a005baaf351583eb3930fa43072a830",
"notice/MICROSOFT-ROCKETBOX-MIT.md":"17474e386e0b9e1a700cc3d06b2b0882a2c376d9c6b49c7f8274409b8f8d2352",
"notice/ROCKETBOX-THREEJS-MIT.md":"5d7e8299f1815672b173d74b78bee2798a5a6d4ea553a873c786590b3268b43c",
"notice/ROCKETBOX-CREDITS.md":"05fc20126f73a3e03b963d53265854d0675213a65f02608d100cdcc1888f9d32",
}
# Previously reviewed immutable story and pose evidence, no generated faces.
PROTECTED=(
("script_native_combined_cedar_lab","source_curve_receipt.json.txt","bc4c0c60e1efd438bd723a431892f22c107e21903b4ebda3a6e799ce0e8e16c7","46c0f700c692d478123a659abb1ae789c50f5127521df21b1811ab5db2bb1dc2","story-98577acfebfb2397118e731a","actor-158de5f113d26847","5d4a40718cda2083551fa1223ee86370b75f68136844087fe6db9e33ce7a990c","Male_Adult_01"),
("script_native_combined_kapok_lab","corrected_pose_receipt.json.txt","cf506ce6dc815dc70ef4f0ae00b4428a0b9c701ca65801012e6643a46857b51a","87f5639200ce0e6be023ef518d80514bc27aa8fdfdba84030277a120a8e845a6","story-620b11111637bf5bcaf22a87","actor-e774e6388d5ac893","d1a91381fc34800c6b06b70ab931aa1ff7e97d80c62dc5ffec35c65d704deff6","Female_Adult_01"),
("script_native_mountain_preflight_lab","actual_mountain_pose_receipt.json.txt","98fbd4399411a3029cc729d35ceb9cca0b3b37508b9046224da935927065990d","eec1aa34d121b51db25453baebfddc4faa9d18d940dd851a89aa560ff0c2b2b7","story-4f8d86b5aa85ae3d2967d54b","actor-1956364835884165","90016921e8b5311105be5af3e27320faece645e8e90720fe569f179588f5e9d6","Male_Adult_12"),
("script_native_verdant_cast_lab","actual_pose_receipt.json.txt","8a5a68470807edd25c64e6db80f8dffb0d4d4c72ee748b23d6c1477bcab540ae","90389307ea617bc83de2d535515eaeae371cf1f9abe4d1a3d1af93cc9dc1d1a3","story-d11ebc39c7c59a0550ed8875","actor-b89927c97f86d83e","783318c9e1585d51d230eecfb98a262d4de49c0babc1f0e7ad44036c0f0187f0","Male_Adult_04"),
)
class ProfileHold(ValueError):pass

def require(condition,message):
    if not condition:raise ProfileHold(message)

def digest(value):
    return sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")).hexdigest()

def _read(root,name,expected):
    p=Path(root)/name
    require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(Path(root).resolve()),"Missing source evidence "+name)
    data=p.read_bytes()
    require(sha256(data).hexdigest()==expected,"Changed exact source evidence "+name)
    return data

def verified_sources(root=ROOT):
    for path,h in PINS.items():_read(root,path,h)
    pins=json.loads(_read(root,"rocketbox_pins.json",PINS["rocketbox_pins.json"]))
    roster={};protected=[]
    for folder,receipt,ph,rh,sid,aid,dh,asset in PROTECTED:
        p=json.loads(_read(root,folder+"/proposal.json",ph))
        r=json.loads(_read(root,folder+"/"+receipt,rh))
        c=p["original_compiled"]; b=p["source_binding"]; s=b["source_identity"]
        m=pins["models"][asset]; a=pins["animations"][m["sex"]]
        require(c["story_id"]==sid and digest(c["actors"][aid])==dh and b["actor_id"]==aid
                and b["world_id"] in c["worlds"] and s["source_asset"]==asset
                and s["model_sha256"]==m["sha256"] and s["animation_sha256"]==a["sha256"],"Protected original identity mismatch")
        require(p["render_authorized"] is False and r["status"]=="actual_walk_pose_geometry_pass_native_render_hold"
                and r["actorId"]==aid and r["ticks"]==121 and len(r["rows"])==121 and r["failures"]==[]
                and r["rasterCount"]==0 and r["renderAuthorized"] is False and r["source"]["model"]==m["sha256"]
                and r["source"]["anim"]==a["sha256"] and r["source"]["bones"]==m["bones"]
                and r["source"]["triangles"]==m["triangles"] and r["source"]["skinMeshes"]>0,
                "Actual pose evidence mismatch")
        require(m["license"]==a["license"]==pins["source"]["license"]=="MIT","Source license mismatch")
        profile={"source_asset":asset,"model_file":m["file"],"model_sha256":m["sha256"],"model_bytes":m["bytes"],
                 "animation_file":a["file"],"animation_sha256":a["sha256"],"animation_bytes":a["bytes"],
                 "source_sex":m["sex"],"age_category":"adult","wardrobe_scope":"modern_neutral",
                 "bones":m["bones"],"triangles":m["triangles"],"source_commit":pins["source"]["commit"],
                 "upstream_commit":pins["source"]["upstreamCommit"],"license":"MIT",
                 "source_notices":{k:v for k,v in PINS.items() if k.startswith("notice/")},
                 "walk_pose_receipt_sha256":rh,"walk_pose_receipt_path":folder+"/"+receipt,
                 "source_clips":sorted(pins["approvedPairs"][asset]),"verified_walk_source_only":True,
                 "unknown_appearance_fields":["body","height_m","age_band","palette","hair","face_detail"],
                 "native_status":"HOLD_NEW_WORLD_ACTUAL_GAIT_REQUIRED"}
        roster[asset]=profile
        protected.append({"story_id":sid,"actor_id":aid,"source_asset":asset,"model_sha256":m["sha256"],
                          "legacy_design_sha256":dh,"proposal_sha256":ph,"walk_pose_receipt_sha256":rh})
    require(len({x["model_sha256"] for x in protected})==len(protected)==4,"Protected roster collision")
    return roster,protected

def _compile(item):
    require(type(item) is dict and set(item)=={"script","constraints"} and type(item["script"]) is str,"Original script and explicit actor constraints required")
    try:raw=script_to_intent(item["script"])
    except ValueError as e:raise ProfileHold("Unsupported script: "+str(e)) from e
    c=raw["compiled"];rules=item["constraints"]
    require(type(rules) is dict and set(rules)==set(c["actors"]),"One constraint record per actor required")
    options={}
    for aid,q in rules.items():
        require(type(q) is dict and {"sex","age_category","wardrobe_scope"}<=set(q)<={"sex","age_category","wardrobe_scope","source_asset"},"Unsupported appearance constraint")
        require(q["sex"] in ("any","male","female") and q["age_category"]=="adult" and q["wardrobe_scope"]=="modern_neutral","Only adult modern neutral source profiles supported")
        require("source_asset" not in q or type(q["source_asset"]) is str,"Invalid source constraint")
        sex=set()
        for shot in c["shots"]:
            for t in shot["cast"]:
                if t["actor_id"]!=aid:continue
                w=c["worlds"][shot["world_id"]]
                require(w["era"]=="modern" and w["sky"]=="day" and w["water"]=="none","Only modern dry daylight source planning supported")
                require(all(a["kind"]=="walk" for a in t["actions"]),"No verified general idle/turn source")
                caption=shot["caption"].lower().rstrip(".!?").strip()
                if re.search(r"\bchalti hai$",caption):sex.add("female")
                elif re.search(r"\bchalta hai$",caption):sex.add("male")
        require(len(sex)<=1 and (not sex or q["sex"]=="any" or q["sex"] in sex),"Conflicting explicit grammatical sex")
        options[aid]={**q,"sex":next(iter(sex)) if sex else q["sex"]}
    return raw,options

def _assemble(items,roster,reserved,*,mode):
    require(type(items) is list and 1<=len(items)<=5,"Expected 1–5 scripts")
    require(mode in ("live_lab","synthetic_test_only"),"Unknown planning mode")
    compiled=[];choices={};stories=set(r["story_id"] for r in reserved);aids=set(r["actor_id"] for r in reserved)
    for it in items:
        raw,options=_compile(it)
        sid=raw["compiled"]["story_id"]
        require(sid not in stories,"Duplicate or protected story; use exact replay instead")
        stories.add(sid)
        for aid,q in options.items():
            require(aid not in aids,"Duplicate or protected actor")
            aids.add(aid)
            choices[(sid,aid)]=sorted(n for n,r in roster.items()
                if q["sex"] in ("any",r["source_sex"]) and q.get("source_asset",n)==n)
        compiled.append((raw,it))
    ordered=sorted(choices,key=lambda k:(len(choices[k]),k));assigned={}
    used={r["model_sha256"] for r in reserved}
    def select(index):
        if index==len(ordered):return True
        key=ordered[index]
        for n in choices[key]:
            h=roster[n]["model_sha256"]
            if h in used:continue
            used.add(h);assigned[key]=n
            if select(index+1):return True
            used.remove(h);del assigned[key]
        return False
    require(select(0),"No complete unique verified source assignment in current batch")
    plans=[]
    for raw,it in compiled:
        c=deepcopy(raw["compiled"]);sid=c["story_id"]
        c["version"]=VERSION;c["status"]="SOURCE_PROFILE_PLAN_NATIVE_HOLD";c["mode"]=mode
        c["source_sha256"]=raw["source_sha256"];c["original_compiled_sha256"]=digest(raw["compiled"])
        c["actors"]={aid:{"actor_id":aid,"story_id":sid,**deepcopy(roster[assigned[sid,aid]])} for aid in c["actors"]}
        for shot in c["shots"]:
            for track in shot["cast"]:
                track.pop("design_sha256")
                track["source_profile_sha256"]=digest(c["actors"][track["actor_id"]])
        require(c["render_authorized"] is False,"Unexpected render authorization")
        plans.append(c)
    return plans

def initial_ledger(root=ROOT):
    _,protected=verified_sources(root)
    return {"version":VERSION,"batch_id":BATCH,"protected":protected,"journal":[]}

def _validated_ledger(root,ledger,expected):
    roster,protected=verified_sources(root)
    base={"version":VERSION,"batch_id":BATCH,"protected":protected,"journal":[]}
    if ledger is None:
        require(expected is None,"Unexpected ledger digest without ledger")
        return roster,base,deepcopy(protected),[]
    require(type(expected) is str and digest(ledger)==expected,"Trusted expected ledger hash required")
    require(type(ledger) is dict and set(ledger)==set(base) and all(ledger[k]==base[k] for k in ("version","batch_id","protected")),"Protected batch snapshot mismatch")
    require(type(ledger["journal"]) is list and len(ledger["journal"])<=5,"Invalid replay journal")
    reserved=deepcopy(protected);all_plans=[]
    for record in ledger["journal"]:
        require(type(record) is dict and set(record)=={"items","plans_sha256"},"Invalid journal entry")
        plans=_assemble(record["items"],roster,reserved,mode="live_lab")
        require(digest(plans)==record["plans_sha256"],"Journal plan/profile hash mismatch")
        reserved.extend(_reservations(plans));all_plans.extend(zip(record["items"],plans))
    return roster,deepcopy(ledger),reserved,all_plans

def _reservations(plans):
    return [{"story_id":p["story_id"],"actor_id":aid,"source_asset":a["source_asset"],
             "model_sha256":a["model_sha256"],"source_profile_sha256":digest(a)}
            for p in plans for aid,a in p["actors"].items()]

def plan_new_scripts(items,root=ROOT,*,source_native_opt_in=False,ledger=None,expected_ledger_sha256=None):
    require(source_native_opt_in is True,"Explicit source native profile opt-in required")
    roster,live,reserved,_=_validated_ledger(root,ledger,expected_ledger_sha256)
    plans=_assemble(items,roster,reserved,mode="live_lab")
    live["journal"].append({"items":deepcopy(items),"plans_sha256":digest(plans)})
    return {"plans":plans,"ledger":live,"ledger_sha256":digest(live),"render_authorized":False}

def replay_reserved_plan(item,root=ROOT,*,source_native_opt_in=False,ledger,expected_ledger_sha256):
    require(source_native_opt_in is True,"Explicit source native profile opt-in required")
    _,_,_,records=_validated_ledger(root,ledger,expected_ledger_sha256)
    matches=[plan for original,plan in records if original==item]
    require(len(matches)==1,"No exact recorded source profile plan; protected original stories remain v1")
    return deepcopy(matches[0])
