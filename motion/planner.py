"""Input is plain text, never evaluated. All times on a 30 fps grid."""
import re,math,json,os
from pathlib import Path
import locations
import scene_identity
from three.windmill_selector import windmill_requested,windmill_claim,windmill_fields
from three.autumn_selector import requested as autumn_requested,claim as autumn_claim,fields as autumn_fields
from three.rain_selector import requested as rain_requested,claim as rain_claim,fields as rain_fields
from three.rbc_selector import requested as rbc_requested,claim as rbc_claim,fields as rbc_fields
from three.volcano_selector import requested as volcano_requested,claim as volcano_claim,fields as volcano_fields
from three.medaka_selector import requested as medaka_requested,claim as medaka_claim,fields as medaka_fields
from three.fort_contract import fort_requested
from three.historic_library_contract import requested as library_requested
from three.bridge_selector import requested as bridge_requested,VERSION as BRIDGE_VERSION,DURATION as BRIDGE_DURATION
from three.rocketbox_contract import generic_gesture, fixed_door_claim, held_phone_claim, held_device_claim, sit_transition_claim, pickup_carton_claim, assign_story_assets
from three.market_cloth_selector import market_cloth_roles,market_cloth_claim,market_fields
rules={
'disc':r'saucer|satellite dishes|grounded spaceship|zameen par rakhi spaceship|spaceship zameen par|satellite dish|dish antenna|zameen par spaceship|spaceship jais\w*|tashtari',
'satellite':r'satellites?|upgrah|upagrah|orbiter',
'truck':r'pickup|pick.up truck|trucks?|gaadi|gadi|gari|cars?|jeep|tyres?|vehicle',
'letter':r'khat|chitthi|chithi|lifafa|letters?|envelope|note',
'room':r'chair|table|lamp|kursi|mez|kamr\w*|kamre|room|desk',
'wheel':r'train|railway|steam engine|locomotive',
'walk':r'walk\w*|aadmi|insaan|ladki|ladka|mahila|aurat|person|man|woman|girl|boy|paidal|kad[a]?m|boots?|chal(?:ta|ti|te|na|ne)\b|chal rah[aiye]+|chal pad[aiye]+|guzar(?:ta|ti|te|na|ne|gayi|gaya)|daud\w*|daur\w*|bhaag\w*|bhag\w*|run(?:s|ning)?',
'house':r'house|ghar|chimney|cabin|jhopdi|makan|makaan',
'sea':r'samund[ae]r|samudra|ocean|sea|waves?|lah[ae]r\w*|sagar|tsunami|coast',
'space':r'space|stars?|taare|taaron|universe|brahmand|antariksh|galaxy|cosmos',
'road':r'road|sadak|path|raasta|rasta|tracks?|mitti',
'forest':r'forest|jungle|jungal|ped|trees?|fog|kohra|mist|pahad\w*|mountain\w*|toofan\w*|storm|hawa|baarish|barish|rain'}
def has(p,s):return bool(re.search(r'\b(?:'+p+r')\b',s,re.I))
def identify(s):
 for k,p in rules.items():
  if has(p,s):
   if has(r'(?:'+p+r')\s+(?:(?:wahan|kahin|bilkul|bhi|dikh|tha|thi)\s+){0,2}(?:nahi|nahin|nhi)|(?:no|without|bina)\s+(?:a |the )?(?:'+p+r')',s):continue
   return k
 return 'card'
RUN_WORDS=r'daud\w*|daur\w*|bhaag\w*|bhag\w*|run(?:s|ning)?|jog(?:s|ging)?'
def requested_run(sent):
 return has(RUN_WORDS,sent) and not has(r'nahi|nahin|nhi|no|without|not|bina',sent)
def coastal_room(sent):
 # Deliberately narrow: the source house is a modern daylight seaside interior,
 # not arbitrary architecture. Match the whole sentence before caption splitting.
 if not has(r'seaside|coastal|samund[ae]r|samudra|sea|ocean|beach',sent):return None
 if has(r'nahi|nahin|without|no|night|raat|ancient|prachin|historical',sent):return None
 for name,words in [('kitchen',r'kitchen|rasoi'),('gallery',r'gallery|art gallery'),('hall',r'hall|living room')]:
  if has(words,sent):return name
 return None
def quiet_city(sent):
 # The audited source is a quiet, modern, golden-hour street seen from
 # walking POV. It contains parked vehicles, not actors or moving traffic.
 if not all(has(words,sent) for words in (
  r'modern|aadhunik|contemporary',r'city|shehar|shahar|shahr|shehri|nagar',
  r'sadak|street|road|gali',r'empty|deserted|khaali|khali|sunsaan',
  r'shaam|sunset|evening|golden hour')):return False
 if has(r'person|man|woman|girl|boy|aadmi|insaan|ladki|ladka|mahila|aurat|people|log|bheed|crowd|market|bazaar|traffic|moving|running|chalti|chalta|gaadi|gari|car|vehicle|rain|baarish|barish|storm|night|raat|morning|subah|snow|barf|historic|historical|prachin|ancient|purana|nahi|nahin|no|without',sent):return False
 return True
def historical_town(sent):
 # Original empty civilian temperate historical street illustration, not a
 # reconstruction of a named city or actual people. The renderer is daylight.
 if not all(has(words,sent) for words in (r'fictional|imagined|kalpanik|kalpnik',r'empty|khaali|khali|sunsaan|deserted',r'medieval|madhyakaleen|madhyakalin|old historical',r'city|town|shehar|shahar|nagar|kasba',r'street|gali|sadak|road',r'subah|daylight|morning|din')):
  return False
 if has(r'asli|real|modern|aadhunik|night|raat|shaam|sunset|rain|baarish|storm|snow|war|battle|crowd|bheed|log|people|aadmi|insaan|ladki|ladka|man|woman|girl|boy|vehicle|gaadi|car|nahi|nahin|no|without',sent):return False
 return True
def quiet_dune(sent):
 # Invented, unoccupied sand-dune illustration at golden hour, not a
 # real identified desert or a survivor/action reconstruction.
 if not all(has(words,sent) for words in (
  r'desert|registan|registaan',r'dunes?|ret ke teele|ret ke pahaad|ret ke pahad',
  r'empty|deserted|khaali|khali|sunsaan|kalpanik|fictional',
  r'shaam|sunset|evening|golden hour')):return False
 if has(r'sahara|thar|gobi|namib|glamis|real|asli|person|man|woman|girl|boy|aadmi|insaan|ladki|ladka|mahila|aurat|people|log|bheed|crowd|camel|oont|animals?|car|gaadi|gari|truck|vehicle|running|walk|chal\w*|rain|baarish|barish|storm|night|raat|morning|subah|snow|baraf|snow|nahi|nahin|no|without',sent):return False
 return True
WATERFALL_WORDS=r'waterfall|water fall|jharna|jharne|jharnaa|jharno'
STEAM_RAIL_WORDS=r'steam (?:train|locomotive|engine)|steam-powered (?:train|locomotive)|bhaap (?:ka engine|ki railgaadi|ki train|wali railgaadi|wali train)|bhap (?:ka engine|ki train)'
CIVILIAN_AIRCRAFT_WORDS=r'regional turboprop(?: airliner)?|twin turboprop airliner'
CITY_BUS_WORDS=r'city bus(?:es)?|urban bus(?:es)?|shehri bus(?:es)?|local bus(?:es)?'
FERRY_WORDS=r'car ferr(?:y|ies)|civilian ferr(?:y|ies)|passenger ferr(?:y|ies)'
CYCLIST_WORDS=r'female cyclist|woman cyclist|mahila cyclist|aurat cyclist'
HORSE_CART_WORDS=r'horse[- ]drawn (?:cart|carriage)|horse cart|wooden carriage|ghodagadi|ghoda gaadi|ghode ki gaadi'
ARTICULATED_HAULER_WORDS=r'articulated dump truck|articulated construction hauler'
def generic_articulated_hauler(sent):
 # Exact generic civilian steering exterior, no operator, payload or dumping.
 t=' '.join(sent.strip().rstrip('.!?').split()).lower()
 english=r'(?:daylight|morning):? (?:a )?articulated (?:dump truck|construction hauler) (?:turns|drives) (?:along|on) (?:a )?(?:quiet|calm) dry (?:graded )?dirt road'
 hindi=r'(?:subah|din mein) (?:shaant|shant) (?:sookhi|sukhi) (?:kacchi|kachchi) sadak par (?:ek )?articulated (?:dump truck|construction hauler) (?:mudta|mudta hai|chalta hai|chal raha hai)'
 return bool(re.fullmatch(english,t) or re.fullmatch(hindi,t))
def generic_horse_cart(sent):
 # Exact generic standalone historic civilian wood-cart illustration; no named event/driver/rider.
 t=' '.join(sent.strip().rstrip('.!?').split()).lower()
 english=r'(?:daylight|morning):? (?:a )?(?:historic |medieval )?wooden horse[- ]drawn (?:cart|carriage) (?:moves|travels|rolls) (?:along|on) (?:a )?(?:quiet|calm) dry (?:woodland|forest) (?:dirt|unpaved) road'
 hindi=r'(?:subah|din mein) (?:shaant|shant) (?:sookhi|sukhi) (?:jangli|jungle ki) (?:kacchi|kachchi) sadak par (?:ek )?lakdi ki (?:ghodagadi|ghoda gaadi|ghode ki gaadi) (?:chalti|chalti hai|chal rahi hai)'
 return bool(re.fullmatch(english,t) or re.fullmatch(hindi,t))
def standalone_cyclist(sent):
 if not all(has(w,sent)for w in (CYCLIST_WORDS,r'quiet|calm|shaant|shant',r'dry|sookh\w*|sukh\w*',r'paved|pakki|asphalt',r'road|sadak',r'mountain\w*|pahad\w*|pahaad\w*|ghati|hills?|hilly',r'daylight|morning|subah|din',r'cycling|pedal\w*|rid\w*|chal\w*')):return False
 if has(r'girl|child|ladki|ladka|crowd|bheed|passengers?|traffic|busy|race|racing|stunt|jump\w*|crash|accident|wreck|downhill|uphill|turn\w*|brak\w*|stop\w*|park\w*|rain|baarish|barish|wet|snow|barf|fog|kohra|night|raat|shaam|named|real|asli|two|three|multiple|do|teen|kai|many|no|not|without|bina|nahi|nahin',sent):return False
 return True
YACHT_WORDS=r'sailing yacht|sailboat'
def calm_sailing_yacht(sent):
 t=' '.join(sent.strip().rstrip('.!?').split()).lower()
 english=r'(?:a|the|one) (?:generic |fictional )?(?:sailing yacht|sailboat) (?:sails|cruises|travels|moves) (?:on|in|through|along) (?:the )?(?:calm|quiet) coastal waters (?:in daylight|in the morning|during daylight)'
 hindi=r'(?:subah|din mein) (?:shaant|shant) (?:samundari|samudri) tat par (?:ek )?(?:sailing yacht|sailboat) (?:chalti hai|chal rahi hai|guzarti hai)'
 return bool(re.fullmatch(english,t) or re.fullmatch(hindi,t))
def calm_coastal_ferry(sent):
 # A deliberately bounded generic illustration, not a named vessel or event.
 t=' '.join(sent.strip().rstrip('.!?').split()).lower()
 english=r'(?:a|the|one) (?:generic |fictional )?(?:car|civilian|passenger) ferry (?:sails|sailing|cruises|travels|moves) (?:on|in|through|along) (?:the )?(?:calm|quiet) coastal waters (?:in daylight|in the morning|during daylight)'
 hindi=r'(?:subah|din mein) (?:shaant|shant) (?:samundari|samudri|samundri) tat par (?:ek )?(?:car|civilian|passenger) ferry (?:chalti hai|chal rahi hai|guzarti hai)'
 return bool(re.fullmatch(english,t) or re.fullmatch(hindi,t))

def quiet_city_bus(sent):
 # Generic closed-door city bus on dry quiet paved urban daylight road.
 if not all(has(w,sent) for w in (CITY_BUS_WORDS,r'quiet|empty|calm|shaant|shant|sunsaan',r'road|street|sadak|avenue|gali',r'daylight|morning|subah|din',r'dry|sookh\w*|sukh\w*',r'drive\w*|roll\w*|travels?|chalt\w*|chal rah\w*|guzar\w*')):return False
 if has(r'people|person|aadmi|insaan|ladki|ladka|mahila|aurat|man|woman|child|driver|passengers?|bheed|crowd|log|traffic|busy|station|stop\w*|park\w*|ruk\w*|brak\w*|rain|baarish|barish|wet|snow|barf|ice|fog|kohra|night|raat|shaam|crash|collis\w*|accident|wreck|emergency|race|chase|police|military|army|war|historic|named|real|asli|two|three|multiple|do|teen|kai|many|no|not|without|bina|nahi|nahin|buses',sent):return False
 return True
def mountain_coastal_turboprop(sent):
 # Original generic civilian airborne turboprop, clear dry day, hilly coast only.
 if not all(has(w,sent) for w in (CIVILIAN_AIRCRAFT_WORDS,r'mountain\w*|pahad\w*|pahaad\w*|ghati|hills?|hilly',r'coast\w*|seaside|samundari tat|samudri tat|samundri tat|sagar ka tat',r'daylight|morning|subah|din',r'fly\w*|flies|airborne|udt\w*|ud rah\w*|udaan')):return False
 if has(r'person|people|aadmi|insaan|ladki|ladka|mahila|aurat|man|woman|child|crew|pilot|bheed|crowd|log|passengers?|cabin|cockpit|airport|runway|landing|takeoff|take off|land(?:s|ed|ing)?|descend\w*|crash|collis\w*|wreck|accident|emergency|storm|rain|baarish|barish|snow|barf|fog|kohra|night|raat|shaam|real|asli|historic|military|army|war|fighter|named|atr|dash|nahi|nahin|no|not|without|bina|two|three|multiple|do|teen|kai|many',sent):return False
 return True
def mountain_steam_rail(sent):
 # Generic dry daytime steam consist on a straight temperate rail line.
 # No passengers, named event, specific location or accident recreation.
 if not has(r'train|railway|railgaadi|rail|rails|locomotive|tracks?',sent):return False
 if not all(has(w,sent) for w in (STEAM_RAIL_WORDS,r'mountain\w*|pahad\w*|pahaad\w*|ghati|valley',r'daylight|morning|subah|din',r'move\w*|travel\w*|roll\w*|chalt\w*|chal rah\w*|guzar\w*')):return False
 if has(r'person|people|aadmi|insaan|ladki|ladka|mahila|aurat|man|woman|child|passenger|driver|crew|bheed|crowd|log|station|bridge|tunnel|curve|curved|bend|tropical|amazon|snow|barf|rain|baarish|barish|storm|fog|kohra|night|raat|shaam|crash|collis\w*|derail\w*|wreck|accident|brak\w*|stop\w*|halt\w*|ruk\w*|parked|war|real|asli|darjeeling|himalaya\w*|flying scotsman|orient express|nahi|nahin|no|not|without|bina|two|three|multiple|do|teen|kai|many',sent):return False
 return True
def mountain_waterfall(sent):
 # Generic temperate mountain waterfall in daylight, no people or named site.
 if not all(has(w,sent) for w in (WATERFALL_WORDS,r'mountain\w*|pahad\w*|pahaad\w*|ghati|valley',r'daylight|morning|subah|din')):return False
 if has(r'person|people|aadmi|insaan|ladki|ladka|mahila|man|woman|child|crew|bheed|crowd|log|swim\w*|jump\w*|falling man|rescue|death|storm|rain|baarish|barish|night|raat|shaam|tropical|amazon|rainforest|snow|barf|frozen|ice|niagara|victoria|iguazu|angel falls|jog falls|real|asli|nahi|nahin|no|not|without|bina|two|three|multiple|do|teen|kai|many',sent):return False
 return True
def coastal_fishing_boat(sent):
 # Original generic fishing vessel exterior, bounded daylight sea travel.
 if not all(has(w,sent) for w in (r'fishing boat|fishing vessel|machhli pakadne wali (?:naav|boat)|machli pakadne wali (?:naav|boat)',r'sea|ocean|coastal|samund[ae]r|samudra|sagar',r'daylight|morning|subah|din',r'calm|shant|shaant',r'move\w*|sail\w*|travel\w*|chal\w*|guzar\w*|tair\w*')):return False
 if has(r'person|people|driver|captain|crew|fisherman|machhua\w*|aadmi|ladki|ladka|insaan|man|woman|crowd|log|bheed|storm|rain|baarish|barish|night|raat|shaam|sink\w*|doob\w*|tsunami|rescue|surviv\w*|collision|crash|war|pirate|historic|ancient|real|asli|no|not|without|nahi|nahin|bina|two|three|multiple|do|teen|kai|many|sailing ship|cruise|cargo|titanic|shipwreck',sent):return False
 return True
def paved_civilian_car(sent):
 # One generic contemporary sedan, daylight, dry paved mountainous exterior.
 # No occupant, traffic, chase, stunt, accident, historic model, or real likeness.
 if not all(has(words,sent) for words in (
  r'modern|aadhunik|contemporary|electric|ev',r'car|gaadi|gadi|gari|sedan',
  r'paved|pakki|asphalt|tarmac',r'sadak|road',r'mountain\w*|pahad\w*|pahaad\w*|ghati|valley',
  r'daylight|morning|subah|din',r'dry|sookh\w*|sukh\w*',
  r'chal\w*|drive\w*|travels?|rolling|guzar\w*|moves?')):return False
 if has(r'nahi|nahin|no|without|not|bina|rain|baarish|barish|snow|ice|fog|night|raat|shaam|sunset|people|person|aadmi|insaan|man|woman|girl|boy|ladki|ladka|driver|passenger|crowd|bheed|log|traffic|race|chase|crash|accident|jump|police|truck|bus|jeep|parked|stop|stops|ruk\w*|brak\w*|historic|ancient|real|asli|tesla|bmw|toyota|mercedes|ford',sent):return False
 if re.search(r'\b(?:car|gaadi|gadi|gari|sedan)s\b|\b(?:do|teen|chaar|char|two|three|four|multiple|many|several|kai|bahut)\s+(?:(?:modern|aadhunik|electric|contemporary|ev|white|safed|black|kali)\s+){0,3}(?:car|gaadi|gadi|gari|sedan)',sent,re.I):return False
 return True
SCHWARZSCHILD_WORDS=r'schwarzschild black ?hole|schwarzschild kaala chhed|non[- ]rotating black ?hole|non[- ]spinning black ?hole'
def schwarzschild_disk(sent):
 # Generic non-rotating black hole with a disk, not an observed image.
 if not all(has(w,sent) for w in (SCHWARZSCHILD_WORDS,r'accretion dis[ck]|glowing gas dis[ck]|garam gas ki dis[ck]|chamakti gas ki dis[ck]')):return False
 if has(r'kerr|spinning black hole|rotating black hole|m87|sagittarius|interstellar|gargantua|earth|prithvi|surya|real footage|real photo|asli photo|person|people|aadmi|insaan|ladki|ladka|astronaut|spaceship|spacecraft|rocket|satellite|crash|falling into|fall into|entering|inside|two|three|multiple|do|teen|kai|many|no|not|without|nahi|nahin|bina',re.sub(r'non[- ](?:rotating|spinning) black ?hole','static black hole',sent,flags=re.I)):return False
 return True
ORBITAL_VIS_WORDS=r'civilian satellite|fictional satellite'
def fictional_orbital_visual(sent):
 t=' '.join(sent.strip().rstrip('.!?').split()).lower()
 english=r'(?:a|one) civilian satellite orbits a fictional (?:blue|earthlike) planet'
 hindi=r'ek civilian satellite (?:kalpanik|kalpnik) (?:neele|neela) grah ka chakkar lagata hai'
 return bool(re.fullmatch(english,t) or re.fullmatch(hindi,t))
def fictional_space(sent):
 # This source engine contains invented terrain, not real planet maps.
 if not has(r'fictional|imagined|imaginary|kalpanik|kalpnik',sent):return None
 if has(r'nahi|nahin|without|no|earth|saturn|jupiter|mars|mercury|venus|neptune|uranus|real|asli|prithvi|shani|mangal|surya',sent):return None
 if has(r'moon|chand|chaand',sent) and has(r'orbit|ghoom|ghoomta|ghoomti|chakkar',sent):return 'orbit'
 if has(r'ringed|gas giant|ring wala|chhalle|chhalla',sent):return 'ringed'
 if has(r'star|taara|tara|sitara|sitaara',sent):return 'sun'
 if has(r'planet|grah|duniya|world',sent):return 'terran'
 return None
# Narrow opt-in route: explicit solo dry forest, daylight, three stationary
# actions. Unsupported jumps/crouches must not silently become walking.
STATIONARY_WORDS=r'crouch\w*|squat\w*|jump\w*|leap\w*|hop(?:s|ping)?|bend(?:s|ing)?|jhuk\w*|uchhal\w*|uchal\w*|kood\w*|kud\w*|chhalaang'
def stationary_parts(line):
 line=line.strip().rstrip('.!?')
 for pattern in (
  r'((?:Subah|Din mein) (?:sookhe|sukhe) (?:jungle|jangal) mein ek (?:aadmi jhukta hai|mahila jhukti hai)),? (phir seedh[ai] khad[ai] hot[ai] hai),? (phir (?:uchhalt[ai]|koodt[ai]|kudt[ai]|jump kart[ai]) hai)',
  r'(In a dry forest in daylight,? an adult (?:man|woman) crouches),? (then stands),? (then jumps)',
 ):
  m=re.fullmatch(pattern,line,re.I)
  if m:return list(m.groups())
 return None
def plan(raw,*,stationary=False,semantic_synonyms=False,semantic_context=False):
 from three.story_context import scoped_weather,is_actor_pronoun,bind,next_context
 if type(semantic_context) is not bool or (semantic_context and not stationary):raise ValueError('Contextual routes require explicit native lab mode')
 if type(semantic_synonyms) is not bool:raise ValueError('Invalid semantic synonym mode')
 shots=[];frame=0;wet=False;lead_context=None
 for line in raw.replace('|','\n').splitlines():
  line=line.strip()
  if not line or line.startswith('#'):continue
  if stationary and has(STATIONARY_WORDS,line):
   parts=stationary_parts(line)
   if not parts:raise ValueError('Unsupported stationary action or scene; exact dry daylight solo crouch-stand-jump only')
   # Three semantic cuts, exact action clock even when split into shards.
   durations=[max(78,round(30*max(.36*len(parts[0].split())+.35,len(parts[0])/16))),48,60]
   n=sum(durations)
   if n>240:raise ValueError('Stationary route exceeds eight seconds')
   track=[{'frame':20,'action':'crouch','amount':.82},{'frame':durations[0]+10,'action':'stand'},{'frame':durations[0]+durations[1]+10,'action':'jump','height':.28}]
   group=frame
   for part,duration in zip(parts,durations):
    shots.append(dict(clause=part,forced='forest',text=part,scene='forest',start=frame,frames=duration,wet=False,parked=True,stationary_group=group,stationary_version='backdrop-v2',ground_cover='curl-v1',camera_version='director-v1',stationary_frames=n,stationary_track=track))
    frame+=duration
   wet=False;lead_context=None
   continue
  m=re.match(r'^\[([a-z]+)\]\s*',line)
  forced=m[1] if m else None
  if m:
   if forced not in (*rules,*locations.PLACES,*locations.ACTIONS,'card'):raise ValueError('Unknown scene tag')
   line=line[m.end():]
  sentences=re.split(r'(?<=[.!?])\s+',line)
  def explicit_alias(text):
   if not stationary or not semantic_synonyms or scoped_weather(wet,text):return None
   from three.explicit_route_aliases import match_clause
   return match_clause(text,forced,{'civilian_ferry':calm_coastal_ferry,'city_bus':quiet_city_bus,'windmill':windmill_requested,'historical_fort':fort_requested})
  def walk_alias(text):
   if not stationary or not semantic_synonyms or scoped_weather(wet,text):return None
   from three.walk_alias_selector import match_clause
   return match_clause(text,forced,generic_gesture)
  def scene_parts():
   # Preserve a complete, narrowly verified alias clause through an ordinary
   # comma after its time/location cue. Keep original splitting otherwise.
   for sentence in sentences:
    parts=[sentence] if stationary and forced in (None,'forest') and (generic_gesture(sentence) or fixed_door_claim(sentence) or held_phone_claim(sentence) or held_device_claim(sentence) or sit_transition_claim(sentence) or pickup_carton_claim(sentence) or walk_alias(sentence)) else locations.split(sentence)
    if len(parts)>1 and stationary and semantic_synonyms and not scoped_weather(wet,sentence):
     from three.semantic_aliases import select_exact_alias
     if select_exact_alias(sentence,forced,waterfall_guard=mountain_waterfall,ocean_guard=coastal_fishing_boat) or explicit_alias(sentence):parts=[sentence]
    yield from parts
  for sent in scene_parts():
   wet=scoped_weather(wet,sent)
   bridge=stationary and forced in (None,'forest') and not wet and bridge_requested(sent)
   gesture='walk' if bridge else generic_gesture(sent) if stationary and forced in (None,'forest') else None
   exact_walk_alias=walk_alias(sent) if not gesture else None
   if exact_walk_alias:gesture='walk'
   binding=None
   if semantic_context and is_actor_pronoun(sent):
    if forced not in (None,'forest') or wet:raise ValueError('Inherited actor continuation requires same dry woodland context')
    binding=bind(sent,lead_context,generic_gesture);gesture=binding['clip']
   if gesture:
    # Explicit generic adult and daylight dry forest only. Caption cuts share
    # one immutable source clip timeline and the same pinned story actor.
    sex=binding['sex'] if binding else 'female' if has(r'woman|mahila|aurat',sent) else 'male'
    words=sent.split();count=math.ceil(len(words)/10)
    duration=101 if gesture=='phone_text' else 71 if gesture=='phone_talk' else 95 if gesture=='knock_door' else (166 if sex=='female' else 86) if gesture=='wave' else min(151,max(90,round(30*max(.36*len(words)+.35,len(sent)/16))))
    if gesture=='walk':duration=BRIDGE_DURATION if bridge else min(181,max(72,round(30*max(.36*len(words)+.35,len(sent)/16))))
    if gesture=='seat_idle':duration=min(120,max(72,round(30*max(.36*len(words)+.35,len(sent)/16))))
    if gesture=='sit_idle':duration=118
    if gesture=='pickup_carton':duration=37
    group=frame;wet=False
    for i in range(count):
     text=' '.join(words[i*len(words)//count:(i+1)*len(words)//count]);n=(i+1)*duration//count-i*duration//count
     shots.append(dict(clause=sent,forced='forest',text=text,scene='walk' if gesture=='walk' else 'forest',start=frame,frames=n,wet=False,parked=gesture!='walk',rocketbox_clip=gesture,rocketbox_requested_sex=sex,rocketbox_group=group,rocketbox_frames=duration,**({'bridge_version':BRIDGE_VERSION,'bridge_clause':sent} if bridge else {})))
     if exact_walk_alias:
      from three.walk_alias_selector import VERSION as WALK_ALIAS_VERSION
      shots[-1].update(walk_alias_version=WALK_ALIAS_VERSION,walk_alias_clause=sent)
     if binding:shots[-1]['context_binding']=binding
     frame+=n
    lead_context=next_context(sent,group,binding,generic_gesture,gesture) if semantic_context else None
    continue
   lead_context=None
   if stationary and pickup_carton_claim(sent):raise ValueError('Exact pickup supports only generic adult man picking up slim carton from table in dry daylight woodland; no arbitrary boxes, women or put-down/release')
   if stationary and sit_transition_claim(sent):raise ValueError('Sit transition supports only generic dry daylight woodland adult man sitting down on a chair; no female or stand-up transition')
   if stationary and held_device_claim(sent):raise ValueError('Device-reading route verifies only generic dry daylight woodland adult woman looking at an already-held phone; no literal tap/text/pickup')
   if stationary and held_phone_claim(sent):raise ValueError('Held phone route verifies only generic dry daylight woodland adult woman already holding a phone to her ear; no pickup/call/lip-sync')
   if stationary and fixed_door_claim(sent):raise ValueError('Fixed cabin door route verifies only generic dry daylight woodland adult woman knocking on a closed door; no opening')
   ext_alias=explicit_alias(sent)
   ext_route=ext_alias.route if ext_alias else None
   interior=coastal_room(sent) if forced in (None,'room') else None
   space=fictional_space(sent) if forced in (None,'space') else None
   orbital_visual=fictional_orbital_visual(sent) if stationary and forced in (None,'space','satellite') else False
   if stationary and has(ORBITAL_VIS_WORDS,sent) and not orbital_visual:raise ValueError('Orbital route verifies only generic fictional educational civilian visual shell; no operational or named mission detail')
   if orbital_visual:space=None
   schwarzschild=schwarzschild_disk(sent) if stationary and forced in (None,'space') else False
   if stationary and has(SCHWARZSCHILD_WORDS,sent) and not schwarzschild:raise ValueError('Schwarzschild route verifies generic nonrotating black hole with accretion disk only')
   city=quiet_city(sent) if forced in (None,'city') else False
   historical=historical_town(sent) if forced in (None,'city') else False
   dunes=quiet_dune(sent) if forced in (None,'desert') else False
   paved=paved_civilian_car(sent) if stationary and forced in (None,'truck','mountain') else False
   ocean=coastal_fishing_boat(sent) if stationary and forced in (None,'ship','sea') else False
   waterfall=mountain_waterfall(sent) if stationary and forced in (None,'mountain','forest') else False
   cloth_roles=market_cloth_roles(sent) if stationary and forced in (None,'city') else ()
   if stationary and market_cloth_claim(sent) and not cloth_roles:raise ValueError('Market cloth route verifies fictional empty daylight historical awnings/banners only')
   medaka=medaka_requested(sent) if stationary and forced in (None,'freshwater') else False
   if stationary and medaka_claim(sent) and not medaka:raise ValueError('Medaka route verifies clear shallow gentle freshwater stream rice fish in daylight only')
   volcano=volcano_requested(sent) if stationary and forced in (None,'mountain') else False
   if stationary and volcano_claim(sent) and not volcano:raise ValueError('Volcano route verifies only generic fictional dry volcanic mountain eruption with lava and ash at dusk')
   rbc=rbc_requested(sent) if stationary and forced in (None,'card') else False
   if stationary and rbc_claim(sent) and not rbc:raise ValueError('RBC route verifies generic nonclinical capillary-flow scientific illustration only')
   rain_path=rain_requested(sent) if stationary and forced in (None,'forest') else False
   if stationary and rain_claim(sent) and not rain_path:raise ValueError('Rain route verifies generic empty gently rainy woodland path with reflective puddles in overcast daylight only')
   autumn=autumn_requested(sent) if stationary and forced in (None,'forest') else False
   if stationary and autumn_claim(sent) and not autumn:raise ValueError('Autumn route verifies generic dry daylight maple woodland trail with falling leaves only')
   windmill=windmill_requested(sent) if stationary and forced in (None,'mountain') else False
   if ext_route=='windmill':windmill=True
   if stationary and windmill_claim(sent) and not windmill:raise ValueError('Windmill route verifies generic turning old tower windmill in dry daytime mountain meadow only')
   steam_rail=mountain_steam_rail(sent) if stationary and forced in (None,'mountain','wheel') else False
   civilian_aircraft=mountain_coastal_turboprop(sent) if stationary and forced in (None,'plane','mountain') else False
   if stationary and has(CIVILIAN_AIRCRAFT_WORDS,sent) and not civilian_aircraft:raise ValueError('Civilian turboprop route verifies generic dry daylight hilly coast flight only')
   city_bus=quiet_city_bus(sent) if stationary and forced in (None,'truck','city') else False
   civilian_ferry=calm_coastal_ferry(sent) if stationary and forced in (None,'ship','sea') else False
   sailing_yacht=calm_sailing_yacht(sent) if stationary and forced in (None,'ship','sea') else False
   if stationary and has(YACHT_WORDS,sent) and not sailing_yacht:raise ValueError('Sailing yacht verifies only generic calm daylight coastal fixed-trim cruise, no crew, motor, docking or named event')
   bicycle=standalone_cyclist(sent) if stationary and forced in (None,'road','mountain') else False
   horse_cart=generic_horse_cart(sent) if stationary and forced in (None,'road','mountain','forest') else False
   articulated_truck=generic_articulated_hauler(sent) if stationary and forced in (None,'truck','road','mountain') else False
   if stationary and has(ARTICULATED_HAULER_WORDS,sent) and not articulated_truck:raise ValueError('Articulated hauler verifies only generic civilian dry daylight graded dirt-road turn, no driver, load or dumping')
   if stationary and has(HORSE_CART_WORDS,sent) and not horse_cart:raise ValueError('Horse cart route verifies one generic wood cart moving on quiet dry daylight woodland dirt road only')
   if stationary and has(CYCLIST_WORDS,sent) and not bicycle:raise ValueError('Cyclist route verifies one standalone generic adult female cycling in quiet dry paved daylight mountain road only')
   if ext_route=='city_bus':city_bus=True
   if ext_route=='civilian_ferry':civilian_ferry=True
   if stationary and has(FERRY_WORDS,sent) and not civilian_ferry:raise ValueError('Ferry route verifies generic calm daylight coastal cruise only')
   # Opt-in exact aliases only for otherwise unmatched verified waterfall/ocean.
   # Preserve all prior route precedence, original clauses and captions.
   if bicycle and (ext_alias or any((interior,space,schwarzschild,city,historical,dunes,paved,ocean,waterfall,cloth_roles,steam_rail,civilian_aircraft,autumn,windmill,city_bus,civilian_ferry))):raise ValueError('Standalone cyclist cannot overlap another explicit route')
   if medaka and (ext_alias or any((interior,space,schwarzschild,city,historical,dunes,paved,ocean,waterfall,cloth_roles,steam_rail,civilian_aircraft,autumn,windmill,city_bus,civilian_ferry,bicycle,horse_cart,rain_path,rbc,volcano))):raise ValueError('Medaka macro freshwater cannot overlap another explicit route')
   if horse_cart and (ext_alias or any((interior,space,schwarzschild,city,historical,dunes,paved,ocean,waterfall,cloth_roles,steam_rail,civilian_aircraft,autumn,windmill,city_bus,civilian_ferry,bicycle,rain_path,rbc,volcano))):raise ValueError('Standalone horse cart cannot overlap another explicit route')
   if sailing_yacht and (ext_alias or any((interior,space,schwarzschild,city,historical,dunes,paved,ocean,waterfall,cloth_roles,steam_rail,civilian_aircraft,autumn,windmill,city_bus,civilian_ferry,bicycle,rain_path,rbc,volcano,horse_cart,articulated_truck))):raise ValueError('Standalone sailing yacht cannot overlap another explicit route')
   if orbital_visual and (ext_alias or any((interior,space,schwarzschild,city,historical,dunes,paved,ocean,waterfall,cloth_roles,steam_rail,civilian_aircraft,autumn,windmill,city_bus,civilian_ferry,bicycle,rain_path,rbc,volcano,horse_cart,articulated_truck,sailing_yacht))):raise ValueError('Standalone fictional satellite illustration cannot overlap another explicit route')
   if articulated_truck and (ext_alias or any((interior,space,schwarzschild,city,historical,dunes,paved,ocean,waterfall,cloth_roles,steam_rail,civilian_aircraft,autumn,windmill,city_bus,civilian_ferry,bicycle,rain_path,rbc,volcano,horse_cart))):raise ValueError('Standalone articulated truck cannot overlap another explicit route')
   if ext_alias and any((interior,space,schwarzschild,city,historical,dunes,paved,ocean,waterfall,cloth_roles,steam_rail,civilian_aircraft,autumn,
                         windmill and ext_route!='windmill',city_bus and ext_route!='city_bus',civilian_ferry and ext_route!='civilian_ferry')):
    raise ValueError('Conflicting exact alias and existing primary route')
   if stationary and semantic_synonyms and not wet and not ext_alias and not any((interior,space,schwarzschild,city,historical,dunes,paved,ocean,waterfall,cloth_roles,steam_rail,civilian_aircraft,city_bus,civilian_ferry,bicycle,horse_cart,articulated_truck,sailing_yacht,orbital_visual,autumn,windmill,rain_path,rbc,volcano,medaka)):
    from three.semantic_aliases import select_exact_alias
    alias=select_exact_alias(sent,forced,waterfall_guard=mountain_waterfall,ocean_guard=coastal_fishing_boat)
    waterfall=alias=='waterfall'
    ocean=alias=='ocean'
   if stationary and has(CITY_BUS_WORDS,sent) and not city_bus:raise ValueError('City bus route verifies generic quiet dry daylight driving only')
   if stationary and has(STEAM_RAIL_WORDS,sent) and not steam_rail:raise ValueError('Steam railway route verifies generic dry actor-free daylight mountain locomotive only')
   if stationary and has(WATERFALL_WORDS,sent) and not waterfall:raise ValueError('Waterfall route verifies generic actor-free dry daylight mountain waterfall only')
   vehicle_group=frame
   words=sent.split()
   if not words:continue
   if any(len(w)>27 for w in words):raise ValueError('Use short speakable words, no URLs')
   count=math.ceil(len(words)/10)
   for i in range(count):
    txt=' '.join(words[i*len(words)//count:(i+1)*len(words)//count])
    kind=forced or identify(txt)
    if kind=='card' and not forced and count>1:kind=identify(sent)
    frames=max(51,round(30*max(.36*len(txt.split())+.35,len(txt)/16)))
    if frames>180:raise ValueError('Split long line for caption readability')
    parked=has(r'parked|khad[ia]|ruki|ruka|stationary|stopped|band|nahi chali|nahi chal',sent)
    if kind in ('disc','truck') and has(r'udne|udti|flying away|takeoff|take off',sent) and not forced:kind='card'
    shot=dict(clause=sent if count==1 else txt,forced=forced,text=txt,scene=kind,start=frame,frames=frames,wet=wet,parked=parked)
    if stationary and forced in (None,'card') and library_requested(sent) and count==1:
     shot.update(forced='card',scene='card',_library_request=True)
    if stationary and forced in (None,'card') and fort_requested(sent) and count==1:
     shot.update(forced='card',scene='card',_fort_request=True)
    elif ext_route=='historical_fort' and count==1:
     from three.explicit_route_aliases import VERSION as FORT_ALIAS_VERSION
     shot.update(forced='card',scene='card',_fort_request=True,fort_alias=FORT_ALIAS_VERSION)
    if requested_run(sent):shot['gait']='run'
    if interior:
     # Whole-sentence visual meaning survives caption segmentation.
     shot.update(forced='room',scene='room',interior_kind=interior,coastal_interior=True,interior_day=has(r'morning|subah|din|daylight|sunrise',sent))
    if any(locations.positive(sent,locations.PLACES[k]) for k in ('forest','mountain')):
     shot['crowd_terrain_explicit']=True
    if space:
     shot.update(forced='space',scene='space',fictional_space=True,space_preset=space)
    if orbital_visual:
     shot.update(forced='satellite',scene='satellite',orbital_visual='fictional-civilian-satellite-v1',orbital_group=vehicle_group,wet=False,parked=False)
    if schwarzschild:
     shot.update(forced='space',scene='blackhole',schwarzschild_route='schwarzschild-disk-v1',blackhole_group=vehicle_group,blackhole_style=['push','arc','pull'][(locations.seed(raw,'blackhole-camera')+vehicle_group)%3],wet=False,parked=False)
    if city:
     shot.update(forced='city',scene='city',quiet_city=True)
    if historical:
     shot.update(forced='city',scene='city',historical_town=True)
    if cloth_roles:
     shot.update(market_fields(sent,wet=wet,group=vehicle_group))
    if dunes:
     shot.update(forced='desert',scene='desert',dune_illustration=True)
    if paved:
     shot.update(forced='mountain',scene='truck',road_vehicle='evsedan24-v1',road_vehicle_group=vehicle_group,road_vehicle_mode='drive',parked=False)
    if ocean:
     shot.update(forced='sea',scene='ship',ocean_route='fishing-boat-v1',ocean_group=vehicle_group,parked=False)
    if waterfall:
     shot.update(forced='mountain',scene='waterfall',waterfall_route='mountain-fall-v1',waterfall_group=vehicle_group,parked=False)
    if medaka:
     shot.update(medaka_fields(sent,wet=wet,group=vehicle_group))
    if volcano:
     shot.update(volcano_fields(sent,wet=wet,group=vehicle_group))
    if rbc:
     shot.update(rbc_fields(sent,group=vehicle_group))
    if rain_path:
     shot.update(rain_fields(sent,group=vehicle_group))
    if autumn:
     shot.update(autumn_fields(sent,wet=wet,group=vehicle_group))
    if windmill:
     shot.update(windmill_fields(ext_alias.canonical if ext_route=='windmill' else sent,wet=wet,group=vehicle_group))
    if steam_rail:
     if wet:raise ValueError('Steam railway route requires dry terrain')
     shot.update(forced='mountain',scene='wheel',steam_rail='mountain-steam-v1',rail_group=vehicle_group,parked=False)
    if civilian_aircraft:
     if wet:raise ValueError('Civilian turboprop route requires clear dry daylight')
     shot.update(forced='mountain',scene='plane',civilian_aircraft='regional-turboprop-v1',aircraft_group=vehicle_group,parked=False)
    if city_bus:
     if wet:raise ValueError('City bus route requires dry daylight')
     shot.update(forced='city',scene='truck',city_bus='non-step-city-bus-v1',bus_group=vehicle_group,parked=False)
    if civilian_ferry:
     if wet:raise ValueError('Ferry route requires clear calm daylight')
     shot.update(forced='sea',scene='ship',civilian_ferry='car-ferry-v1',ferry_group=vehicle_group,parked=False)
    if sailing_yacht:
     if wet:raise ValueError('Sailing yacht route requires daylight calm water')
     shot.update(forced='sea',scene='ship',sailing_yacht='sailing-yacht-v1',yacht_group=vehicle_group,parked=False)
    if bicycle:
     if wet:raise ValueError('Cyclist route requires dry daylight')
     shot.update(forced='mountain',scene='road',bicycle_route='generic-female-cyclist-v1',bicycle_group=vehicle_group,parked=False)
    if horse_cart:
     if wet:raise ValueError('Horse cart route requires dry daylight')
     shot.update(forced='mountain',scene='road',carriage_route='generic-wooden-horse-cart-v1',carriage_group=vehicle_group,parked=False)
    if articulated_truck:
     if wet:raise ValueError('Articulated truck route requires dry daylight')
     shot.update(forced='mountain',scene='truck',articulated_truck_route='generic-articulated-hauler-v1',articulated_truck_group=vehicle_group,parked=False)
    shots.append(shot)
    frame+=frames
 if not shots or frame>30*300:raise ValueError('Use 1 to 300 seconds per job')
 result=scene_identity.annotate(raw, locations.arrange(raw,shots))
 if stationary and any(q.get('rocketbox_clip') for q in result):result=assign_story_assets(result,' '.join(raw.casefold().split()))
 return result
def stamp(i):
 s,ms=divmod(round(i*1000/30),1000)
 return f'00:{s//60:02}:{s%60:02},{ms:03}'
if __name__=='__main__':
 raw=os.getenv('STORY','').strip() or Path('../script.txt').read_text(encoding='utf-8-sig')
 shots=plan(raw)
 out=Path('output');out.mkdir(exist_ok=True)
 (out/'plan.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2))
 (out/'captions.srt').write_text(''.join(f"{i+1}\n{stamp(q['start'])} --> {stamp(q['start']+q['frames'])}\n{q['text']}\n\n" for i,q in enumerate(shots)))
 kinds=set(s['scene'] for s in shots)
 print(len(shots),'shots. Text-only cards:',[i+1 for i,x in enumerate(shots) if x['scene']=='card'])
 if os.getenv('STRICT')=='true' and 'card' in kinds:raise SystemExit('Unmatched line. See plan.json')
