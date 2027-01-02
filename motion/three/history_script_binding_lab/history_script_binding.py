"""Dormant strict fictional historical script → generated source world data binding.
No external facts, native actor, renderer, raster, or production route."""
from __future__ import annotations
import hashlib,importlib.util,json,math,re,sys
from collections import defaultdict
from pathlib import Path
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parent
PINS={'density_infill.py':'4daa9ecef02222c7bd9f358bf382c2e90f6f8edab22353625b1ab15c6cf547f7',
      'timber_graph.py':'21a00bcda18c47f87b774f57c2cf72b0df7298a99a973e38f707bf6e66faa421',
      'street_props.py':'b44a867843de36628f6d2822138959fe6753f08bcf908fbf225fa24fce2d20bb',
      'market_pair_balance.py':'83015f84a9d57ecc45ed1be8f85e6ff4a4dada0ccce3f5a821df8ce72cc78765'}
def require(q,m):
 if not q:raise ValueError(m)
def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def canon(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def obj_digest(x):return digest(canon(x))
def load_exact(name,path):
 path=Path(path);require(not path.is_symlink(),'Unexpected source symlink');path=path.resolve()
 require(path.is_file() and not path.is_symlink() and hashlib.sha256(path.read_bytes()).hexdigest()==PINS[path.name],'Changed exact source '+path.name)
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def bind_sources(base,joinery=None,props=None):
 base=Path(base).resolve();density=load_exact('_history_script_density',base/'history_density_lab/density_infill.py')
 planner,facade=density.bind_labs(base/'history_data_lab',base/'history_facade_data_lab')
 timber=load_exact('_history_script_timber',Path(joinery or base/'history_joinery_lab')/'timber_graph.py')
 detail=load_exact('_history_script_props',Path(props or base/'history_variants_lab')/'street_props.py')
 return density,planner,facade,timber,detail

HEADER=re.compile(r'^(?:a |ek )?(?:fictional|imaginary|kalpanik|kalpnik) (?:medieval european|madhyakaleen european|medieval europe inspired) (village|gaon|town|shehar|shahar|market|bazaar|bazar)(?: scene)?[.!?]?$')
SCALE={'village':'village','gaon':'village','town':'town','shehar':'town','shahar':'town','market':'market','bazaar':'market','bazar':'market'}
# Bounded strict script vocabulary; unsupported actual era/place/person/action is rejected, not invented.
WORDS=set("""a an the same that this in on along at under near beside toward towards through from to and then is are was were
quiet calm empty silent peaceful busy crowded crowd people market bazaar bazar village town street lane road plaza doorway door entrance
stone cobbled paved wooden old narrow wide slowly walking walks walk stops stop standing stands stand waits wait looks look houses building buildings
merchant shopkeeper villager dukandaar dukandar gaonwala gaonwali person man woman awning canopy planter
ek wahi woh wo usi yeh ye yahan wahan hai hain tha thi ke ki ka mein main me se par paas taraf tak niche neeche upar
aur phir gali sadak rasta raste darwaza darwaze gaon shehar shahar bazaar bazar shaant shant khali khaali bheed bhara bhari log
chalta chalti chalte chal rahe rahi rukta rukti rukte ruk khada khadi khade dekhta dekhte dheere dheere-se tezi
nahi nahin not no without gam la gamla gamle
""".split())
BUSY=re.compile(r'\b(?:busy|crowded|bheed\s+bhar[ai]|bheed\s+hai)\b')
QUIET=re.compile(r'\b(?:quiet|calm|empty|silent|peaceful|shaant|shant|khali|khaali|no crowd|not crowded|bheed nahi(?:n)?)\b')
NEG_BUSY=re.compile(r'\b(?:not busy|not crowded|no crowd|without crowd|bheed nahi(?:n)?)\b')
ROLE_PAT={'merchant':re.compile(r'\b(?:merchant|shopkeeper|dukandaar|dukandar)\b'),'villager':re.compile(r'\b(?:villager|gaonwala|gaonwali)\b')}
WALK=re.compile(r'\b(?:walks|walking|walk|chalta|chalti|chalte|chal rahe|chal rahi)\b')
STOP=re.compile(r'\b(?:stops|stop|rukta|rukti|rukte|ruk)\b')
STAND=re.compile(r'\b(?:stands|standing|stand|waits|wait|khada|khadi|khade)\b')
PROP_PAT={'awning':re.compile(r'\b(?:awning|canopy)\b'),'planter':re.compile(r'\b(?:planter|gamla|gamle)\b')}
def parse_script(script,requested_seed):
 require(isinstance(script,str) and 0<len(script.encode('utf-8'))<=1600 and type(requested_seed) is int and 0<=requested_seed<2**32,'Invalid bounded script or seed')
 # Raw text remains untouched in output; normalize only private match input.
 lines=script.splitlines();require(2<=len(lines)<=8 and all(l.strip() for l in lines),'Need explicit fictional scene header and 1–7 original caption lines')
 norm=lambda x:re.sub(r'\s+',' ',x.strip().lower().replace('-',' '))
 h=HEADER.fullmatch(norm(lines[0]));require(h,'Unsupported real/unspecified historical place, era or scale; explicit fictional medieval European header required')
 scale=SCALE[h.group(1)];busy=False;quiet=False;roles=set();props=set();frames=[{'caption':lines[0],'semantic':'world-context','roles':[],'actions':[],'props':[]}]
 for raw in lines[1:]:
  s=norm(raw);words=re.findall(r'[a-z]+',s);require(words and not re.search(r'\d|[^a-z\s.,!?;:\-]',s),'Unsupported caption characters or dated/real claim')
  require(all(w in WORDS for w in words),'Unverified place/person/era or unsupported caption vocabulary: '+','.join(sorted(set(words)-WORDS)))
  local_roles=[k for k,v in ROLE_PAT.items() if v.search(s)];require(len(local_roles)<=1,'Multiple simultaneous main roles unsupported')
  # Negative occupancy phrasing is not positive crowd permission.
  local_busy=bool(BUSY.search(s) and not NEG_BUSY.search(s));local_quiet=bool(QUIET.search(s));busy|=local_busy;quiet|=local_quiet
  local_props=[k for k,v in PROP_PAT.items() if v.search(s)]
  require(not(local_props and re.search(r'\b(?:no|not|without|nahi|nahin)\b',s)),'Ambiguous negative prop permission')
  local_actions=[k for k,v in [('walk',WALK),('stop',STOP),('stand',STAND)] if v.search(s)]
  require(len(local_actions)<=1,'Compound action requires unsupported separate narration beat')
  if local_actions and not local_roles and not(local_busy or re.search(r'\b(?:people|log|crowd)\b',s)):raise ValueError('Action missing explicit actor role')
  if local_actions and re.search(r'\b(?:no|not|without|nahi|nahin)\b',s) and not NEG_BUSY.search(s):raise ValueError('Negative actor action unsupported')
  if re.search(r'\b(?:people|log|crowd)\b',s) and not local_roles and not NEG_BUSY.search(s) and not (local_busy or busy):raise ValueError('People/crowd caption needs explicit busy scene context')
  require(local_roles or local_props or local_busy or local_quiet or local_actions or re.search(r'\b(?:road|street|lane|gali|sadak|rasta|houses|buildings|plaza)\b',s),'Unsupported narrative beat')
  roles.update(local_roles);props.update(local_props)
  frames.append({'caption':raw,'semantic':'actor-beat' if local_roles else 'crowd-beat' if local_busy or re.search(r'\b(?:people|log|crowd)\b',s) and not NEG_BUSY.search(s) else 'environment-beat','roles':local_roles,'actions':local_actions,'props':local_props})
 require(not(busy and quiet),'Conflicting quiet and busy occupancy; separate scenes required')
 require(not busy or scale=='market','Explicit busy crowd route is currently bounded to fictional market')
 require(scale!='market' or busy or quiet,'Market needs explicit quiet or busy occupancy')
 require(len(roles)<=2 and len(props)<=2,'Unsupported world roster')
 raw=script;sid=digest(raw);seed=int(digest(f'history-world-v1:{requested_seed}:{sid}')[:8],16);world_id='history-'+digest(f'{sid}:{seed}')[:16]
 return {'originalScript':raw,'scriptSHA256':sid,'requestedSeed':requested_seed,'worldSeed':seed,'worldID':world_id,'scale':scale,'occupancy':'busy' if busy else 'quiet' if quiet else 'unspecified-no-crowd','roles':sorted(roles),'props':sorted(props),'captions':frames,'fictionalDisclosure':'Fictional medieval European-inspired world; not a factual reconstruction.'}
def physical_world(plan,facade):
 buildings={p['id']:Polygon(p['footprint']) for p in plan['plots']}
 roads=[(i,LineString(r['points']),float(r['width'])) for i,r in enumerate(plan['roads'])]
 paved=unary_union([l.buffer(w/2) for _,l,w in roads]+[Polygon(plan['plaza'])]);central=unary_union([l.buffer(.75) for _,l,_ in roads])
 require(all(w>=1.5 for _,_,w in roads) and all(not central.intersects(p) for p in buildings.values()),'Broken 1.5m actual actor corridor')
 entrances=[LineString([b['entrance'],b['street_camera_point']]).buffer(.45,cap_style=2) for b in facade['buildings']]
 return buildings,roads,paved,central,entrances
def chosen_route(plan,density,roads,world_id):
 if density and density.get('route'):
  r=density['route'];pts=[list(r[0]['a']),*[list(q['b']) for q in r]];ids=[q['rid'] for q in r]
 else:
  # Small quiet village uses actual original sparse road network, not an invented fixed route.
  eligible=[(i,l,w) for i,l,w in roads if l.length>=8 and w>=1.5]
  require(eligible,'No safe village walking road')
  i,l,w=max(eligible,key=lambda x:(min(x[1].length,20),-x[0]));pts=[list(x) for x in l.coords];ids=[i]
 line=LineString(pts);require(line.is_valid and line.length>=8,'Invalid physical logical route')
 return {'id':world_id+'-walk','points':pts,'roadIndices':ids,'length_m':line.length,'clearCorridor_m':1.5,'nativeMotion':'HOLD_NOT_RENDERED'}
def reserve_crowd(plan,facade,route,world_id,seed,props,world):
 buildings,roads,paved,central,entrances=world
 prop_shapes=[Polygon(p['xz']) for p in props]
 # Reserve real walkable paved edge or plaza only, outside 1.5m through corridor plus body radius and actual entrance access.
 blocked=central.buffer(.35).union(unary_union(entrances).buffer(.35))
 if prop_shapes:blocked=blocked.union(unary_union(prop_shapes).buffer(.35))
 allowed=paved.buffer(-.35).difference(blocked)
 route_line=LineString(route['points']);focus=Polygon(plan['plaza']).buffer(3).union(route_line.buffer(5))
 allowed=allowed.intersection(focus)
 candidates=[]
 if not allowed.is_empty:
  x0,z0,x1,z1=allowed.bounds;step=1.25
  for i in range(math.floor(x0/step),math.ceil(x1/step)+1):
   for j in range(math.floor(z0/step),math.ceil(z1/step)+1):
    x=(i+.5)*step;z=(j+.5)*step;pt=Point(x,z)
    if not allowed.contains(pt):continue
    if any(pt.distance(q)<.35 for q in buildings.values()) or pt.distance(central)<.35 or any(pt.distance(q)<.35 for q in entrances+prop_shapes):continue
    rank=digest(f'{seed}:market-slot:{i}:{j}');candidates.append((rank,x,z))
 candidates.sort()
 slots=[]
 for _,x,z in candidates:
  if any(math.hypot(x-s['xz'][0],z-s['xz'][1])<1.2 for s in slots):continue
  slots.append({'id':f'{world_id}-crowd-{len(slots):02d}','xz':[x,z],'role':'explicit market crowd reservation','bodyRadius_m':.30,'nativeWardrobeRig':'HOLD_NO_VERIFIED_HISTORIC_RIG'})
  if len(slots)==12:break
 require(len(slots)>=6,'HOLD_BUSY_MARKET_INSUFFICIENT_SAFE_CROWD_SLOTS')
 return {'slots':slots,'candidateCapacityLowerBound':len(candidates),'reservedBodySpacing_m':1.2,'throughCorridorPreserved_m':1.5,'allowedArea_m2':allowed.area,'nativeCrowd':'HOLD_NO_HISTORIC_RIG_OR_MOTION'}
def compile_script(script,requested_seed,*,base,joinery=None,props=None,lab_only=False,market_pair_route=None):
 require(lab_only is True,'Dormant script binding lab only')
 intent=parse_script(script,requested_seed);density,planner,facade,timber,detail=bind_sources(base,joinery,props)
 seed=intent['worldSeed'];plan=planner.make(seed);density_result=None
 # Village stays sparse; explicitly town/market uses meaningful connected density infill.
 if market_pair_route is not None:
  # Explicit, bounded recovery of a reviewed route generated by the original graph.
  # No automatic seed change, no generic release and no alteration of normal infill.
  require(intent['scale']=='market' and intent['occupancy']=='busy','Pair recovery requires explicit busy market')
  require(isinstance(market_pair_route,(list,tuple)) and 1<=len(market_pair_route)<=8 and all(type(x) is int and x>=0 for x in market_pair_route),'Invalid reviewed road sequence')
  matching=[r for r in density.routes(plan) if [e['rid'] for e in r]==list(market_pair_route)]
  require(len(matching)==1,'Reviewed road sequence is absent or ambiguous in original graph')
  pair=load_exact('_history_script_market_pair',Path(base)/'history_market_balance_lab'/'market_pair_balance.py')
  density_result=pair.solve_route(plan,matching[0],lab_only=True,base=Path(base))
 elif intent['scale']!='village':
  density_result=density.infill(plan,Path(base)/'history_data_lab',Path(base)/'history_facade_data_lab')
 if density_result is not None:
  if density_result['status']!='PASS_DATA_DENSITY':return {'status':'HOLD_DENSITY','intent':intent,'sourceDensityStatus':density_result['status'],'fullNativeVisual':'HOLD'}
  plan=density_result['plan']
 count=len(plan['plots']);scale_ok=6<=count<=14 if intent['scale']=='village' else 15<=count<=26
 if not scale_ok:return {'status':'HOLD_SCALE','intent':intent,'buildingCount':count,'fullNativeVisual':'HOLD'}
 fac=facade.compile_plan(plan,seed);j=timber.compile_joinery(plan,fac,lab_only=True)
 if j['status']!='PASS_DATA_JOINERY':return {'status':'HOLD_JOINERY','intent':intent,'sourceJoineryStatus':j['status'],'fullNativeVisual':'HOLD'}
 world=physical_world(plan,fac);buildings,roads,paved,central,entrances=world
 route=chosen_route(plan,density_result,roads,intent['worldID']);line=LineString(route['points'])
 require(not any(line.buffer(.75).intersects(p) for p in buildings.values()),'Logical route corridor blocked')
 # One reserved source prop per explicitly requested role, never auto-dress quiet scripts.
 requested=intent['props'];available=detail.plan_props(plan,fac,requested);chosen=[]
 for role in requested:
  options=[q for q in available if q['role']==role]
  if not options:return {'status':'HOLD_EXPLICIT_PROP','intent':intent,'unsupportedProp':role,'fullNativeVisual':'HOLD'}
  chosen.append(min(options,key=lambda q:(line.distance(Polygon(q['xz'])),q['building'])))
 crowd=None
 if intent['occupancy']=='busy':
  try:crowd=reserve_crowd(plan,fac,route,intent['worldID'],seed,chosen,world)
  except ValueError as e:return {'status':str(e),'intent':intent,'fullNativeVisual':'HOLD'}
 roles={role:{'id':intent['worldID']+'-'+role,'role':role,'historicalRigWardrobe':'HOLD_NO_VERIFIED_HISTORIC_RIG'} for role in intent['roles']}
 actors=[]
 for caption in intent['captions']:
  ids=[roles[r]['id'] for r in caption['roles']]
  actor={'caption':caption['caption'],'semantic':caption['semantic'],'roleIDs':ids,'actions':caption['actions'],'propRoles':caption['props'],'routeRef':route['id'] if 'walk' in caption['actions'] else None}
  if 'stop' in caption['actions'] and ids and re.search(r'\b(?:doorway|door|entrance|darwaza|darwaze)\b',caption['caption'].lower()):
   # Source entrance must be reachable from the preceding actual walk endpoint; never teleport.
   end=route['points'][-1];eligible=[]
   for q in fac['buildings']:
    ref=q['street_camera_point'];entrance=q['entrance'];connector=LineString([end,ref]);access=LineString([ref,entrance])
    if connector.length>4.0 or not paved.buffer(1e-7).covers(connector.buffer(.30)) or any(connector.buffer(.30).intersects(v) for v in buildings.values()):continue
    if any(access.buffer(.30,cap_style=2).intersects(v) for k,v in buildings.items() if k!=q['id']):continue
    eligible.append((connector.length+access.length,q,connector.length,access.length))
   if eligible:
    _,b,cl,al=min(eligible,key=lambda x:(x[0],x[1]['id']))
    actor['sourceEntranceRef']={'building':b['id'],'xz':b['entrance'],'streetRef':b['street_camera_point'],'routeEndpoint':end,'connectorLength_m':cl,'doorAccessLength_m':al,'nativeAction':'HOLD_NO_HISTORIC_RIG'}
   else:actor['actionHold']='HOLD_NO_CONTIGUOUS_ENTRANCE_FROM_WALK_ENDPOINT'
  if 'stand' in caption['actions'] and 'awning' in caption['props']:actor['sourcePropRef']=next((q['building'] for q in chosen if q['role']=='awning'),None)
  actors.append(actor)
 roster={'buildings':[{'id':intent['worldID']+'-'+p['id'],'sourceID':p['id'],'footprint':p['footprint'],'stories':p['stories']} for p in plan['plots']],'roads':[{'id':f"{intent['worldID']}-road-{i}",'points':r['points'],'width_m':r['width']} for i,r in enumerate(plan['roads'])],'plaza':plan['plaza'],'actors':list(roles.values()),'props':chosen,'crowd':crowd,'walkRoute':route}
 require([q['caption'] for q in actors]==intent['originalScript'].splitlines(),'Original captions changed')
 return {'schema':'historical-script-world-binding-v1','status':'PASS_DATA_SCRIPT_WORLD','intent':intent,'worldRoster':roster,'worldRosterSHA256':obj_digest(roster),'sourcePlanSHA256':obj_digest(plan),'sourceFacadeSHA256':obj_digest(fac),'sourceJoinerySHA256':obj_digest(j),'sourceGeometryMetrics':{'buildingCount':count,'sourceFacade':fac['metrics'],'sourceJoinery':j['geometryMetrics'],'boundsXZ':list(paved.bounds),'plazaArea_m2':Polygon(plan['plaza']).area,'density':density_result['after'] if density_result else None},'captionBindings':actors,'plan':plan,'facade':fac,'joinery':j,'fullNativeVisual':'HOLD_NO_RENDER_OR_HISTORIC_RIG'}

def main():
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--script',type=Path,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--base',type=Path,required=True);p.add_argument('--joinery',type=Path);p.add_argument('--props',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--lab-only',action='store_true');p.add_argument('--market-pair-route',nargs='+',type=int);a=p.parse_args()
 out=a.out.resolve();require(a.lab_only and out.is_relative_to(Path.cwd().resolve()) and out.suffix=='.json' and not out.exists() and not a.out.is_symlink() and out.parent.is_dir(),'Need new isolated output and explicit lab-only mode')
 r=compile_script(a.script.read_bytes().decode('utf-8'),a.seed,base=a.base,joinery=a.joinery,props=a.props,lab_only=True,market_pair_route=a.market_pair_route)
 with out.open('x') as f:json.dump(r,f,ensure_ascii=False)
 if not r['status'].startswith('PASS_'):raise SystemExit(2)
if __name__=='__main__':main()
