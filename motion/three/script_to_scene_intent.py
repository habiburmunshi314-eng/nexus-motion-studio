"""Bounded natural-caption adapter for the dormant procedural scene-intent IR.

Original captions are retained verbatim (surrounding whitespace excepted).
This is an exact grammar for a small explicit vocabulary, not a general NLP,
animation, renderer, route selector, or source/asset authorization system.
Unsupported text is held rather than mapped to something similar.
"""
from __future__ import annotations
from copy import deepcopy
from hashlib import sha256
import math
import re
from .procedural_scene_intent import VERSION, FPS, compile_intent, compile_batch

ADAPTER_VERSION="script-to-procedural-intent-v1"
# Deliberately bounded surface language. A phrase outside the complete grammar
# must never be accepted by searching for a few matching keywords.
_EN_ERA={"prehistoric":"prehistoric","ancient":"ancient","medieval":"medieval",
         "early modern":"early_modern","modern":"modern"}
_HI_ERA={"aadim":"prehistoric","pracheen":"ancient","prachin":"ancient",
         "madhyakaleen":"medieval","aadhunik":"modern","adhunik":"modern"}
_EN_BIOME={"tropical highland valley":"tropical_forest","dense tropical forest":"tropical_forest","tropical forest":"tropical_forest",
           "dense jungle":"tropical_forest","jungle":"tropical_forest",
           "dense woodland":"temperate_forest","woodland":"temperate_forest",
           "temperate forest":"temperate_forest","forest":"temperate_forest",
           "mountains":"mountains","mountain valley":"mountains","grassland":"grassland"}
_HI_BIOME={"ghana jungle":"tropical_forest","ghane jungle":"tropical_forest",
           "ghana jangal":"tropical_forest","jungle":"tropical_forest","jangal":"tropical_forest",
           "sookha van":"temperate_forest","van":"temperate_forest",
           "pahadi ghati":"mountains","pahar":"mountains","pahad":"mountains","maidan":"grassland"}
_SCALE={"small":(36,700),"wide":(100,2600),"vast":(180,5200)}
_HI_SCALE={"chhote":"small","bade":"wide","vishal":"vast"}
_PROP={"tree":"tree","boulder":"boulder","hut":"hut","bench":"bench","well":"well","wooden cart":"wooden_cart"}
_HI_PROPS={"ped":"tree","chattan":"boulder","jhopdi":"hut","bench":"bench","kuan":"well","lakdi ki gaadi":"wooden_cart"}
_ROLES={"traveler","traveller","guide","villager","explorer","merchant","herder","scholar"}
_HI_ROLES={"yatri":"traveler","musafir":"traveler","vyapari":"merchant","gaavwala":"villager","charwaha":"herder","vidwan":"scholar"}
_RESERVED={"a","an","the","they","he","she","it","we","you","i","woh","wo","vo","ek","phir","then","back","in","mein","there","us","her","him","unka","usne","aadmi","ladki","ladka","mahila","aurat","man","woman","girl","boy","child","crowd","people"}
_NAME=r"[a-z][a-z0-9-]{0,30}"

def _alts(table):
    return "(?:"+"|".join(re.escape(k) for k in sorted(table,key=len,reverse=True))+")"

_EN_SCENE=re.compile(
    rf"in (?:a|the) (?:(?P<scale>{_alts(_SCALE)}) )?(?P<era>{_alts(_EN_ERA)}) "
    rf"(?P<biome>{_alts(_EN_BIOME)})(?: called (?P<name>{_NAME}))?"
    rf"(?: with (?P<props>[a-z ,]+?))?"
    r"(?: beside a (?P<water>stream|pond))?(?: (?P<sky>in daylight|under overcast skies|at dusk))?, (?P<action>.+)\Z")
_HI_SCENE=re.compile(
    rf"(?:ek )?(?:(?P<scale>{_alts(_HI_SCALE)}) )?(?P<era>{_alts(_HI_ERA)}) "
    rf"(?P<biome>{_alts(_HI_BIOME)})(?: naam (?P<name>{_NAME}))?"
    rf"(?: jahan (?P<props>[a-z ,]+?))?"
    r"(?: (?P<water>dhaara|talab) ke paas)?(?: (?P<sky>din|badal|shaam) mein)? mein, (?P<action>.+)\Z")
# A name is mandatory when revisiting a world. Never guess which jungle.
_REVISIT=re.compile(rf"(?:back in|wapas) (?P<name>{_NAME})(?: mein)?, (?P<action>.+)\Z")
_EN_ACTIONS={
    "walks":"walk","walks forward":"walk","stops":"idle","stands still":"idle","waits":"idle",
    "turns left":"left","turns right":"right"}
_EN_THEY={"walk":"walk","walk forward":"walk","stop":"idle","stand still":"idle","wait":"idle","turn left":"left","turn right":"right"}
_HI_ACTIONS={
    "aage chalta hai":"walk","aage chalti hai":"walk","chalta hai":"walk","chalti hai":"walk",
    "rukta hai":"idle","rukti hai":"idle","khada rehta hai":"idle","khadi rehti hai":"idle",
    "baayen mudta hai":"left","baayen mudti hai":"left","dayen mudta hai":"right","dayen mudti hai":"right",
    "baaye mudta hai":"left","baaye mudti hai":"left","daaye mudta hai":"right","daaye mudti hai":"right"}
_EN_ACTOR=rf"(?:(?:a|the) {_alts(_ROLES)}|they|he|she|{_NAME})"
_HI_ACTOR=rf"(?:ek {_alts(_HI_ROLES)}|{_alts(_HI_ROLES)}|woh|wo|{_NAME})"
_EN_ACTION=re.compile(rf"(?P<actor>{_EN_ACTOR}) (?P<action>{_alts(_EN_ACTIONS)})(?: for (?P<seconds>[1-9]|10) seconds?)?\Z")
_EN_THEY_ACTION=re.compile(rf"(?P<actor>they) (?P<action>{_alts(_EN_THEY)})(?: for (?P<seconds>[1-9]|10) seconds?)?\Z")
_HI_ACTION=re.compile(rf"(?P<actor>{_HI_ACTOR}) (?:(?P<seconds>[1-9]|10) second )?(?P<action>{_alts(_HI_ACTIONS)})\Z")

def _need(v,msg):
    if not v:raise ValueError(msg)
def _hash(*parts):
    return sha256("\0".join(str(p) for p in parts).encode("utf-8")).hexdigest()
def _seed(*parts):return int(_hash(*parts)[:8],16)
def _round(x):return round(x,8) or 0
def _heading(x):return _round(math.atan2(math.sin(x),math.cos(x)))
def _captions(script):
    _need(type(script)is str and 1<=len(script.strip())<=24000 and len(script)<=24000,"Require bounded plain captions")
    _need(all(c.isprintable() or c in "\n\r\t" for c in script),"Unsupported script control character")
    # Preserve actual caption text; no dropping unrecognized paragraphs.
    items=[x.strip()for x in re.split(r"(?<=[.!?])\s+|[\r\n]+",script.strip()) if x.strip()]
    _need(1<=len(items)<=128 and all(len(x)<=500 for x in items),"Too many/long captions")
    return items
def _normalized(c):
    return " ".join(c.casefold().split()).rstrip(".").strip()

def _objects(text,table,extent):
    if not text:return []
    parts=re.split(r"\s*,\s*|\s+and\s+|\s+aur\s+",text)
    names=[]
    for p in parts:
        p=re.sub(r"^(?:a |an |ek )","",p.strip())
        _need(p in table,"Unsupported or ambiguous static prop: "+p)
        names.append(table[p])
    _need(1<=len(names)<=6 and len(set(names))==len(names),"Explicit unique static props only")
    return [{"id":f"{kind}-{j+1}","kind":kind,"xz_m":[extent*.32*(-1 if j%2 else 1),-extent*.2+j*3],
             "yaw_rad":0,"scale":1}for j,kind in enumerate(names)]

def _world_from(m,story_id,index,roman):
    d=m.groupdict()
    era=(_HI_ERA if roman else _EN_ERA)[d["era"]]
    biome=(_HI_BIOME if roman else _EN_BIOME)[d["biome"]]
    scale=(_HI_SCALE.get(d["scale"],"wide") if roman else d["scale"] or "wide")
    extent,distance=_SCALE[scale]
    detail={"tropical_forest":(.89,36),"temperate_forest":(.72,22),"mountains":(.35,160),"grassland":(.12,12)}
    veg,relief=detail[biome]
    # Explicit narrowly recognized highland forest profile; plain jungle unchanged.
    if not roman and d["biome"]=="tropical highland valley":veg,relief=.83,260
    if "dense" in d["biome"] or "ghan" in d["biome"]:veg=min(.98,veg+.08)
    water={None:"none","stream":"stream","pond":"pond","dhaara":"stream","talab":"pond"}[d["water"]]
    sky={None:"day","in daylight":"day","under overcast skies":"overcast","at dusk":"dusk",
         "din":"day","badal":"overcast","shaam":"dusk"}[d["sky"]]
    wid=d["name"] or f"world-{index:02}"
    _need(wid not in _RESERVED,"Reserved world name")
    world={"id":wid,"seed":_seed(story_id,"world",wid),"biome":biome,"era":era,"extent_m":extent,
           "distance_m":distance,"relief_m":min(500,relief*({"small":.7,"wide":1,"vast":1.5}[scale])),
           "vegetation_cover":_round(veg),"water":water,"sky":sky,
           "objects":_objects(d["props"],_HI_PROPS if roman else _PROP,extent)}
    return world,d["name"],d["action"]

def _cast_profile(story_id,actor_name):
    # Procedural design descriptor, not a rendered likeness. Story namespace
    # plus actor name determine the seed; schema does not express sex/identity
    # of a real person. Reject such explicit requirements below.
    h=bytes.fromhex(_hash(story_id,"cast",actor_name))
    return {"id":f"actor-{_hash(story_id,actor_name)[:16]}","style":"realistic",
            "body":("slender","average","stocky")[h[0]%3],
            "height_m":round(1.55+h[1]/255*.38,3),
            "age_band":("young_adult","adult","older_adult")[h[2]%3],
            "palette":("earth","olive","ochre","slate","cream","burgundy","charcoal")[h[3]%7],
            "hair":("short","long","bald","tied")[h[4]%4],"face_detail":"fine",
            "seed":int.from_bytes(h[5:9],"big")}

def _speaker(text,roman,existing,known_names,*,new_world,caption):
    if text in {"they","woh","wo"}:
        _need(existing is not None and not new_world,"Pronoun lacks current unambiguous actor")
        return existing
    # The IR has no sex field. Gendered English pronouns and explicit
    # demographic descriptors must not be represented as a random body.
    _need(text not in {"he","she"},"Explicit gender unsupported by current actor IR; use a named adult/role")
    if text.startswith(("a ","the ","ek ")):
        article,name=text.split(" ",1);name=_HI_ROLES.get(name,name).replace("traveller","traveler")
        _need(name in _ROLES,"Unsupported actor role")
        if article in {"a","ek"}:_need(existing is None and name not in known_names,"Ambiguous repeated indefinite actor")
        else:_need(existing==name or (new_world and name in known_names),"Definite actor lacks current matching antecedent")
        return name
    name=_HI_ROLES.get(text,text)
    _need(re.fullmatch(_NAME,name) and name not in _RESERVED and name not in _PROP and name not in _HI_PROPS,"Unsupported actor name/role")
    if name not in known_names and name not in _ROLES:
        words=re.findall(r"(?<![A-Za-z0-9-])[A-Z][A-Za-z0-9-]{0,30}(?![A-Za-z0-9-])",caption)
        _need(any(w.casefold()==name for w in words),"New named adult must have an explicit capitalized name")
    if not roman and name in _ROLES and name not in known_names:
        raise ValueError("New role must use an indefinite article")
    # A bare recognized role is contextual, never silently introduced.
    if roman and text in _HI_ROLES:_need(existing==name,"Bare role lacks explicit current antecedent")
    _need(existing is None or existing==name,"New actor in an existing world would spawn/disappear")
    return name

def _action(text,current,known,*,new_world,caption):
    # The initial context determines language only when needed. A complete
    # action grammar may switch language between explicit captions.
    match=_EN_ACTION.fullmatch(text);roman=False;they=False
    if match is None:match=_EN_THEY_ACTION.fullmatch(text);they=match is not None
    if match is None:match=_HI_ACTION.fullmatch(text);roman=True
    _need(match is not None,"Unsupported/ambiguous action: "+text)
    _need(roman or match["actor"]!="they" or they,"Use plural verb with singular they")
    name=_speaker(match["actor"],roman,current,known,new_world=new_world,caption=caption)
    kind=(_HI_ACTIONS if roman else _EN_THEY if they else _EN_ACTIONS)[match["action"]]
    secs=int(match["seconds"] or 2)
    return name,kind,secs*FPS

def _track(kind,ticks,pose,world):
    start=deepcopy(pose);end=deepcopy(pose);duration=ticks/FPS
    if kind=="walk":
        x,z=pose["xz_m"];yaw=pose["yaw_rad"];distance=1.15*duration
        end["xz_m"]=[_round(x+distance*math.sin(yaw)),_round(z+distance*math.cos(yaw))]
    elif kind in {"left","right"}:
        end["yaw_rad"]=_heading(pose["yaw_rad"]+(math.pi/2 if kind=="left" else -math.pi/2))
        kind="turn"
    else:kind="idle"
    _need(all(abs(v)<=world["extent_m"]/2-2 for v in end["xz_m"]),"Walk leaves planned world boundary")
    return {"kind":kind,"ticks":ticks,"start":start,"end":end}

def _camera_track(track,previous,same_world):
    x,z=[(a+b)/2 for a,b in zip(track["start"]["xz_m"],track["end"]["xz_m"])]
    target=[_round(x),1.05,_round(z)]
    if same_world and previous and math.dist(target,previous["look_at_m"])<=2.5:
        # A conservative fixed camera continuation, not measured visibility.
        return "continuous",{"kind":"fixed","focal_mm":previous["focal_mm"],
                             "start_m":deepcopy(previous["end_m"]),"end_m":deepcopy(previous["end_m"]),
                             "look_at_m":deepcopy(previous["look_at_m"])}
    # New shot or camera reframe: an explicit editorial cut, never actor motion.
    return "cut",{"kind":"dolly","focal_mm":35,"start_m":[_round(x+3.3),2.0,_round(z-4.5)],
                  "end_m":[_round(x+2.9),1.9,_round(z-4.0)],"look_at_m":target}

def script_to_intent(script,*,story_id=None):
    """Generate validated explicit intent from recognized complete captions.

    Returns original intent and native-review-only compiled plan. Any unknown
    sentence/action, unsupported actor requirement or ambiguous context holds
    the *entire* script; there is no partial compilation or fallback footage.
    """
    captions=_captions(script)
    sid=story_id if story_id is not None else "story-"+_hash(script)[:24]
    _need(type(sid)is str and re.fullmatch(r"[a-z][a-z0-9_-]{0,63}",sid),"Invalid story identity")
    worlds={};named={};actors={};cast_by_world={};poses={};shots=[];current=None
    for i,caption in enumerate(captions,1):
        text=_normalized(caption)
        world_intro=_EN_SCENE.fullmatch(text);roman=False
        if world_intro is None:world_intro=_HI_SCENE.fullmatch(text);roman=True
        previous=current
        if world_intro:
            world,name,action_text=_world_from(world_intro,sid,len(worlds)+1,roman)
            # An unnamed exact descriptor may be indistinguishable from a
            # prior world; explicit names/revisit handles that ambiguity.
            shape={k:v for k,v in world.items()if k not in {"id","seed"}}
            if name is None:_need(not any(shape=={k:v for k,v in w.items()if k not in {"id","seed"}}for w in worlds.values()),"Ambiguous repeated unnamed world")
            _need(world["id"]not in worlds,"World name already exists; use back in NAME")
            worlds[world["id"]]=world;current=world["id"]
            if name:named[name]=current
        else:
            revisit=_REVISIT.fullmatch(text)
            if revisit:
                _need(revisit["name"]in named,"Unknown named world revisit")
                current=named[revisit["name"]];action_text=revisit["action"]
                _need(current!=previous,"Use a continuation inside current world")
            else:
                _need(current is not None,"First caption requires explicit era and biome")
                action_text=re.sub(r"^(?:then |phir )","",text)
                # No unrecognized location/action is stripped from text.
        world=worlds[current];existing=cast_by_world.get(current)
        name,kind,ticks=_action(action_text,existing,actors,new_world=current!=previous,caption=caption)
        if existing is None:cast_by_world[current]=name
        else:_need(existing==name,"Actor identity changes in persistent world")
        if name not in actors:actors[name]=_cast_profile(sid,name)
        aid=actors[name]["id"]
        key=(current,aid);pose=poses.get(key,{"xz_m":[0,0],"yaw_rad":0})
        action=_track(kind,ticks,pose,world);poses[key]=action["end"]
        trans,camera=_camera_track(action,shots[-1]["camera"]if shots else None,current==previous)
        shots.append({"id":f"shot-{i:03}","world_id":current,"transition":trans,"caption":caption,
                      "ticks":ticks,"cast":[{"actor_id":aid,"actions":[action]}],"camera":camera})
    spec={"version":VERSION,"story_id":sid,"fps":FPS,"worlds":list(worlds.values()),
          "actors":list(actors.values()),"shots":shots}
    result=compile_intent(spec)
    return {"adapter_version":ADAPTER_VERSION,"source_sha256":sha256(script.encode()).hexdigest(),
            "intent":spec,"compiled":result,"native_render_authorized":False}

def compile_scripts(scripts):
    """Up to five different script strings. Existing batch gate checks cast design separation."""
    _need(type(scripts)is list and 1<=len(scripts)<=5,"Expected 1–5 scripts")
    built=[script_to_intent(s)for s in scripts]
    plans=compile_batch([x["intent"]for x in built])
    _need(all(x["compiled"]==p for x,p in zip(built,plans)),"Batch compiled output mismatch")
    return built
