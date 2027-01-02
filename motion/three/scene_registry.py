"""Original offline NEXUS capability contract prototype; not a natural-language AI.

Keep private/text input as data. Only code-owned, reviewed registrations may supply
matcher, prepare hooks, local renderer page and immutable source pins. No executable
paths, external URL, code, or route tags come from narration.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from copy import deepcopy
from hashlib import sha256
import json
import re
from types import MappingProxyType
from typing import Any, Callable, Mapping
from urllib.parse import urlencode, urlsplit
import unicodedata

JSONMapping = Mapping[str, Any]
Matcher = Callable[[str], bool]
PlanGuard = Callable[[JSONMapping], bool]
SetupCheck = Callable[[JSONMapping, JSONMapping], str]
FrameCheck = Callable[[JSONMapping, int, JSONMapping], str]
StepCheck = Callable[[JSONMapping, JSONMapping], None]
NativeCollect = Callable[[JSONMapping, int, JSONMapping, JSONMapping], dict]
PreviousPose = Callable[[JSONMapping, JSONMapping], str]

# Bounded vocabulary is evidence, not a full natural-language parse.
# Multiword/narrow subjects are not conflated with generic nouns.
SUBJECTS = {
    'steam_rail': r'steam (?:train|locomotive|engine)|steam.powered (?:train|locomotive)|bhaap (?:ka engine|ki railgaadi|ki train|wali railgaadi|wali train)|bhap (?:ka engine|ki train)',
    'waterfall': r'waterfall|water fall|jharna|jharne|jharnaa|jharno',
    'fishing_boat': r'fishing boat|fishing vessel|machhli pakadne wali (?:naav|boat)|machli pakadne wali (?:naav|boat)',
    'car': r'car|cars|sedan|gaadi|gadi|gari|ev',
    'plane': r'airplane|aeroplane|plane|aircraft|hawai jahaz|hawaai jahaaz|viman|vimaan',
    'person': r'person|man|woman|girl|boy|human|aadmi|insaan|ladki|ladka|mahila|aurat',
    'crowd': r'crowd|crowded|bheed|bheedh|people|log',
    'interior': r'kitchen|rasoi|gallery|living room|hall',
    'fabric': r'banner|banners|curtain|curtains|awning|awnings|cloth|parda|parde|kapda',
    'planet': r'planet|moon|star|grah|chand|chaand|taara|sitara',
}
PLACES = {
    'mountain': r'mountains?|pahad\w*|pahaad\w*|ghati|valley',
    'forest': r'forest|jungles?|jungle|jangal|woods|woodland',
    'sea': r'sea|ocean|coastal|samund[ae]r|samudra|sagar',
    'desert': r'desert|registan|registaan|dunes?',
    'city': r'city|town|market|bazaar|shehar|shahar|nagar|kasba',
    'room': r'room|kamra|kamre|kitchen|rasoi|hall',
    'space': r'space|antariksh|orbit|galaxy',
}
ACTIONS = {
    'move': r'move\w*|travel\w*|roll\w*|sail\w*|chalt\w*|chal rah\w*|guzar\w*|tair\w*',
    'walk': r'walk\w*|paidal',
    'run': r'run\w*|jog\w*|daud\w*|daur\w*|bhaag\w*|bhag\w*',
    'flow': r'flow\w*|pour\w*|beht\w*|baras\w*|gir\w*',
    'wave': r'wave\w*|leh[ra]\w*|haath hila\w*',
    'talk': r'talk\w*|speak\w*|bol\w*',
    'stop': r'stop\w*|halt\w*|ruk\w*|parked|stationary',
    'sink': r'sink\w*|doob\w*',
}
LIGHTS = {'day':r'daylight|morning|subah|din|sunrise', 'night':r'night|raat|midnight|andhera', 'twilight':r'sunset|evening|shaam|golden hour'}
WEATHER = {'wet':r'rain\w*|storm\w*|baarish|barish|toofan\w*|wet', 'dry':r'dry|sookh\w*|sukh\w*|clear sky', 'mist':r'fog|mist|kohra|dhund', 'snow':r'snow\w*|barf|ice'}
NEGATION = r'no|not|without|bina|nahi|nahin|nhi|never'
CHANGE = r'another|different|new|dusra|dusri|naya|nayi|alag|meanwhile|instead|ab doosra|ab dusra'
# Explicit, bounded synonym expansion: append canonical evidence rather than
# deleting/replacing words. This preserves all exclusion terms for old guards.
# No fuzzy similarity, embeddings, translation model, or invented nouns.
ALIASES=(
 (r'dawn|daybreak|sunrise|sunlit|savera|savere', 'morning'),
 (r'pahari|pahaari', 'pahaadi'),
 (r'water cascade|cascading water', 'waterfall'),
 (r'fishing craft', 'fishing boat'),
 (r'tranquil|still waters', 'calm'),
 (r'glide(?:s|ing)?|aage badh(?:ta|ti|te) hai', 'moves'),
)
def selector_text(text: str) -> tuple[str,...]:
    raw=norm(text)
    additions=tuple(v for p,v in ALIASES if has(p,raw) and not has(v,raw))
    # A single full alternative is deterministic; avoid generating combinations
    # that could obscure conflicting conditions.
    return (text, text+' '+ ' '.join(additions)) if additions else (text,)
PRONOUN = re.compile(r'^(?:(?:phir|fir|then|ab)\s+)?(?:it|woh|wo|yeh|usne|he|she|they)\b',re.I)
NAME = re.compile(r'^[a-z][a-z0-9_-]{0,79}$')
HEX64 = re.compile(r'^[0-9a-f]{64}$')
LOCAL_PAGE = re.compile(r'^[A-Za-z0-9_-]+\.html$')
LOCAL_PREP = re.compile(r'^prepare_[A-Za-z0-9_-]+\.py$')
PREVIOUS_METHOD=re.compile(r'^previous[A-Za-z0-9]+State$')


def norm(text: str) -> str:
    if not isinstance(text,str) or len(text)>30000:
        raise ValueError('Bounded plain-text narration only')
    return ' '.join(unicodedata.normalize('NFKC',text).casefold().split())


def digest(data: Any) -> str:
    return sha256(json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def has(pattern: str, text: str) -> bool:
    return bool(re.search(r'\b(?:'+pattern+r')\b',text,re.I))


def hits(patterns: Mapping[str,str], text: str) -> tuple[str,...]:
    return tuple(k for k,p in patterns.items() if has(p,text))


@dataclass(frozen=True)
class Intent:
    text: str
    subjects: tuple[str,...]
    places: tuple[str,...]
    actions: tuple[str,...]
    lights: tuple[str,...]
    weather: tuple[str,...]
    negated: bool
    conflict: bool
    inherited_subject: bool = False
    inherited_place: bool = False
    actor_ref: str | None = None


def extract(text: str, *, previous: Intent | None=None, story_id: str | None=None) -> Intent:
    n=norm(selector_text(text)[-1])
    s=hits(SUBJECTS,n);p=hits(PLACES,n);a=hits(ACTIONS,n);l=hits(LIGHTS,n);w=hits(WEATHER,n)
    negative=has(NEGATION,n)
    # Forested mountain may be a single setting; room in city may also be valid.
    conflict=(len(set(p)-{'forest'})>1 and not set(p)<= {'city','room'}) or len(l)>1 or ('wet' in w and 'dry' in w)
    inherit_s=inherit_p=False
    continuing=bool(previous and PRONOUN.match(n) and a and not negative and not conflict and not has(CHANGE,n) and not previous.negated and not previous.conflict)
    if continuing and previous:
        # These inherited slots are suggestions only; they do NOT rewrite narration or
        # bypass audited route matchers. No inherited default weather/light.
        if not s and len(previous.subjects)==1:
            s=previous.subjects;inherit_s=True
        if not p and previous.places:
            p=previous.places;inherit_p=True
    actor=None
    if story_id and 'person' in s and 'crowd' not in s and not negative and not conflict and not has(CHANGE,n):
        # A singular narrative lead gets a stable per-story reference; the existing
        # scene_identity renderer profile is still authoritative. Explicit another
        # person/multiple actors need a separate cast-capability pass.
        actor=digest([story_id,'lead'])[:16]
    return Intent(text,s,p,a,l,w,negative,conflict,inherit_s,inherit_p,actor)


@dataclass(frozen=True)
class AssetPin:
    label: str
    sha256: str
    license: str
    source: str

    def __post_init__(self):
        if not NAME.fullmatch(self.label) or not HEX64.fullmatch(self.sha256):
            raise ValueError('Asset requires exact immutable hash')
        if self.license not in ('CC0-1.0','MIT','Apache-2.0','BSD-2-Clause','BSD-3-Clause'):
            raise ValueError('Asset license not reviewed for commercial lab')
        u=urlsplit(self.source)
        if u.scheme!='https' or not u.netloc or u.username or u.password:
            raise ValueError('Asset provenance requires HTTPS source URL')


@dataclass(frozen=True)
class ProofPin:
    sample_index_sha256: str
    native_index_sha256: str
    sample_count: int

    def __post_init__(self):
        if not HEX64.fullmatch(self.sample_index_sha256) or not HEX64.fullmatch(self.native_index_sha256) or type(self.sample_count) is not int or not 10<=self.sample_count<=15:
            raise ValueError('Register only the bounded actual-image/native proof')


@dataclass(frozen=True)
class RouteSpec:
    # This registration is code-owned, not generated from incoming text.
    route: str
    version: str
    subject: str
    scene: str
    location: str
    flag: str
    group: str
    max_world_frames: int
    shard_frames: int
    page: str
    prepare: tuple[str,...]
    pins: tuple[AssetPin,...]
    proof: ProofPin
    matcher: Matcher = field(repr=False,compare=False)
    eligible: PlanGuard = field(repr=False,compare=False)
    check_setup: SetupCheck = field(repr=False,compare=False)
    check_frame: FrameCheck = field(repr=False,compare=False)
    check_step: StepCheck = field(repr=False,compare=False)
    collect_native: NativeCollect = field(repr=False,compare=False)
    previous_method: str
    previous_pose: PreviousPose = field(repr=False,compare=False)

    def __post_init__(self):
        if not all(NAME.fullmatch(x) for x in (self.route,self.version,self.subject,self.scene,self.location,self.flag,self.group)):
            raise ValueError('Invalid code-owned route identifier')
        if self.subject not in SUBJECTS or self.location not in PLACES:
            raise ValueError('Route requires known subject/location slot')
        if self.flag==self.group or self.flag in PROTECTED_KEYS or self.group in PROTECTED_KEYS:
            raise ValueError('Route tags may not overwrite captions/timing/identity')
        if type(self.max_world_frames) is not int or type(self.shard_frames) is not int or not 1<=self.shard_frames<=self.max_world_frames<=900:
            raise ValueError('Invalid route frame bounds')
        if not LOCAL_PAGE.fullmatch(self.page) or not self.prepare or not all(LOCAL_PREP.fullmatch(x) for x in self.prepare):
            raise ValueError('Only code-owned local page/preparer paths')
        if not self.pins or not isinstance(self.proof,ProofPin) or len({p.label for p in self.pins})!=len(self.pins):
            raise ValueError('Route requires unique reviewed source pins')
        if not PREVIOUS_METHOD.fullmatch(self.previous_method) or not all(callable(f) for f in (self.matcher,self.eligible,self.check_setup,self.check_frame,self.check_step,self.collect_native,self.previous_pose)):
            raise ValueError('No unverified route or missing native/shard hook')

    @property
    def pin_digest(self) -> str:
        return digest({'assets':[(p.label,p.sha256,p.license,p.source) for p in self.pins],'proof':[self.proof.sample_index_sha256,self.proof.native_index_sha256,self.proof.sample_count]})

    def patch(self, group: int) -> dict[str,Any]:
        if type(group) is not int or group<0:
            raise ValueError('Group is engine timeline index')
        # Native renderer remains authoritative for runtime metadata/physical checks.
        return {'scene':self.scene,'location':self.location,'light':'day',self.flag:self.version,self.group:group}

    def matches(self,intent: Intent) -> bool:
        # Original sentence or same sentence with allowed exact synonym evidence still needs proven predicate. Inferred
        # subjects cannot silently create synthetic action text.
        if intent.negated or intent.conflict or intent.inherited_subject or self.subject not in intent.subjects:
            return False
        # Require requested environmental setting. A forested valley remains mountain.
        if self.location not in intent.places or 'person' in intent.subjects or 'crowd' in intent.subjects:
            return False
        extra=set(intent.subjects)-{self.subject}
        if extra:
            return False
        return any(self.matcher(x) for x in selector_text(intent.text))

    def validate_plan(self,q: JSONMapping) -> None:
        if q.get(self.flag)!=self.version or q.get('scene')!=self.scene or q.get('location')!=self.location or type(q.get(self.group)) is not int or q[self.group]<0:
            raise ValueError('Registered route tags/context mismatch')
        if type(q.get('layout')) is not int or not 0<=q['layout']<=0xffffffff or type(q.get('frames')) is not int or not 1<=q['frames']<=self.max_world_frames or not self.eligible(q):
            raise ValueError('Registered route exceeds verified plan bounds')

    def native_page(self,q: JSONMapping) -> str:
        self.validate_plan(q)
        if type(q.get('layout')) is not int or not 0<=q['layout']<=0xffffffff:
            raise ValueError('Native layout seed is integer')
        return self.page+'?'+urlencode({'seed':q['layout']})

    def native_row(self,q: JSONMapping,frame: int,res: JSONMapping,meta: JSONMapping) -> dict:
        self.validate_plan(q)
        if type(frame) is not int or not 0<=frame<self.max_world_frames:
            raise ValueError('Frame out of route bounds')
        self.check_setup(meta,q)
        row=self.collect_native(q,frame,res,meta)
        pose=self.check_frame(row,frame,meta)
        if not HEX64.fullmatch(pose):raise ValueError('Missing native pose')
        return row

    def prior_digest(self,raw: JSONMapping,meta: JSONMapping) -> str:
        pose=self.previous_pose(raw,meta)
        if not HEX64.fullmatch(pose):raise ValueError('Missing prior state pose')
        return pose

    def world_key(self,q: JSONMapping) -> tuple:
        self.validate_plan(q)
        # pin_digest binds the plan world to the exact source bundle.
        return (self.route,q['layout'],q[self.group],self.version,self.pin_digest)

    def chunks(self,q: JSONMapping,start: int) -> list[dict]:
        self.validate_plan(q)
        if type(start) is not int or start<0:
            raise ValueError('Invalid global frame start')
        end=start+q['frames']
        return [{'start':a,'end':min(end,a+self.shard_frames),'route':self.route,'prepare':self.prepare,'pin_digest':self.pin_digest} for a in range(start,end,self.shard_frames)]


PROTECTED_KEYS=frozenset(('text','start','frames','actor_profile','crowd_count','scene','location','layout','light','camera','action','wet','parked'))
# Existing primary motions are mutually exclusive. Additional future primary
# capabilities are added here once by the code owner or registered by spec.
PRIMARY_ROUTE_FLAGS=frozenset((
    'waterfall_route','waterfall_group','ocean_route','ocean_group',
    'steam_rail','rail_group','road_vehicle','road_vehicle_group','road_vehicle_mode',
    'stationary_track','stationary_group','civilian_aircraft','aircraft_group',
    'market_cloth_route','market_cloth_roles','market_cloth_group',
    'rocketbox_version','rocketbox_group','rocketbox_clip','rocketbox_asset',
    'rocketbox_prop','rocketbox_source_start','bridge_version','bridge_clause','walk_alias_version','walk_alias_clause',
    # Environmental overlays are not part of these two primary route proofs.
    'scenic_mist','far_fir','scenic_forest','distant_stands','distant_relief','landscape_camera',
    'schwarzschild_route','blackhole_group','blackhole_style','city_bus','bus_group',
    'civilian_ferry','ferry_group','windmill_route','windmill_group','fort_version','fort_fictional','fort_alias','library_version','library_fictional','autumn_route','autumn_group',
))


@dataclass(frozen=True)
class Decision:
    status: str
    route: str | None
    candidates: tuple[str,...]
    reasons: tuple[str,...]


class Registry:
    def __init__(self,specs: tuple[RouteSpec,...]):
        names=[x.route for x in specs];flags=[x.flag for x in specs]
        if len(set(names))!=len(names) or len(set(flags))!=len(flags):
            raise ValueError('Duplicate route or mutable tag')
        self.specs=MappingProxyType({x.route:x for x in specs})

    def select(self,intent: Intent) -> Decision:
        possible=tuple(r.route for r in self.specs.values() if r.subject in intent.subjects)
        exact=tuple(r.route for r in self.specs.values() if r.matches(intent))
        if len(exact)==1:
            r=self.specs[exact[0]]
            reason='original-clause-audited-guard' if r.matcher(intent.text) else 'exact-synonym-audited-guard'
            return Decision('selected',exact[0],possible,(reason,))
        reasons=[]
        if intent.negated:reasons.append('negation-unresolved')
        if intent.conflict:reasons.append('conflicting-context')
        if intent.inherited_subject:reasons.append('continuation-needs-verified-guard')
        if len(intent.subjects)>1:reasons.append('multiple-subjects')
        if not possible:reasons.append('no-registered-capability')
        if not reasons:reasons.append('required-context-or-audited-guard-failed')
        return Decision('ambiguous' if len(exact)>1 else 'held',None,possible,tuple(reasons))

    def resolve_plan(self,q: JSONMapping) -> RouteSpec | None:
        present=[r for r in self.specs.values() if r.flag in q or r.group in q]
        if not present:return None # hand off untouched legacy routes
        if len(present)!=1:raise ValueError('Conflicting registered route tags')
        spec=present[0]
        if any(q.get(key) is not None for key in PRIMARY_ROUTE_FLAGS-{spec.flag,spec.group}):
            raise ValueError('Conflicting existing primary scene tags')
        spec.validate_plan(q);return spec


@dataclass
class WorldEvidence:
    """Per-render-job state, never process-global. One verifier per world."""
    spec: RouteSpec
    q: JSONMapping
    next_frame: int=0
    last_pose: str|None=None
    setup_signature: str|None=None
    last_row: JSONMapping|None=None

    def append(self, *, start: int, rows: list[JSONMapping], meta: JSONMapping, previous_pose: str|None, pin_digest: str):
        spec=self.spec;spec.validate_plan(self.q)
        if pin_digest!=spec.pin_digest or type(start) is not int or start!=self.next_frame or not isinstance(rows,list) or not rows or start+len(rows)>spec.max_world_frames:
            raise ValueError('Missing/mismatched source or contiguous frame span')
        if previous_pose!=self.last_pose:
            raise ValueError('Previous verified pose mismatch')
        signature=spec.check_setup(meta,self.q)
        if not isinstance(signature,str) or not HEX64.fullmatch(signature) or self.setup_signature is not None and signature!=self.setup_signature:
            raise ValueError('World setup changed across shards')
        # Validate every row before updating state (transactional).
        last=self.last_row
        for i,row in enumerate(rows,start):
            pose=spec.check_frame(row,i,meta)
            if not isinstance(pose,str) or not HEX64.fullmatch(pose):
                raise ValueError('Missing authoritative rendered pose digest')
            if last is not None:spec.check_step(last,row)
            last=row
        self.setup_signature=signature
        self.last_row=deepcopy(last)
        self.next_frame+=len(rows)
        self.last_pose=pose
        return self.last_pose

    def finish(self, expected_world_frames: int) -> None:
        if type(expected_world_frames) is not int or not 1<=expected_world_frames<=self.spec.max_world_frames or self.next_frame!=expected_world_frames or self.last_pose is None:
            raise ValueError('Incomplete registered route world')
