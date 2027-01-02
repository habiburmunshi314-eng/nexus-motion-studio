"""Render planned lab-supported scenes at native 1080x1920, exactly 30fps.
No music or narration. Refuse unverified combinations before any rendering.
Uses a local-only browser server, no web assets at render time.
"""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from contextlib import ExitStack
from city_session import city_server,setup_city,city_frame
import base64, os, json, sys, subprocess, wave, io, math, time, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from shard_contract import segments, plan_id
from schwarzschild_contract import verify_meta as bh_meta,render_row as bh_row,camera_digest as bh_digest
from scene_route import resolve_route, outdoor_eligible, validate_plan_routes, route_world_key, crowd_world_id
from shot_camera_contract import verify_camera
from scenic_mist_contract import verify_scenic_mist
from far_fir_contract import verify_far_fir
from woodland_dressing_contract import verify_woodland_dressing
from fort_contract import verify_fort,verify_frame as fort_frame
from historic_library_contract import verify_library,verify_frame as library_frame
from alpine_contract import verify_alpine,verify_frame as alpine_frame
from tropical_contract import verify_tropical,verify_frame as tropical_frame
from rocketbox_contract import validate_meta as rb_meta, validate_row as rb_row, pose_digest as rb_pose
from rocketbox_walk_contract import verify_walk_meta as rbw_meta,verify_walk_row as rbw_row,verify_walk_step as rbw_step,verify_audit as rbw_audit,walk_pose as rbw_pose
from rocketbox_seat_contract import verify_meta as rbs_meta,verify_row as rbs_row,verify_step as rbs_step,pose_digest as rbs_pose
from rocketbox_sit_contract import verify_meta as rbsi_meta,verify_row as rbsi_row,verify_step as rbsi_step,pose_digest as rbsi_pose
from rocketbox_pickup_contract import verify_meta as rbp_meta,verify_row as rbp_row,verify_step as rbp_step,pose_digest as rbp_pose
from road_vehicle_contract import pose as vehicle_pose,render_row as vehicle_row,verify_meta as vehicle_meta
from distant_stand_contract import verify_stands
from mountain_rail_contract import verify_rail,rail_row,rail_step
from waterfall_contract import pose as waterfall_pose,render_row as waterfall_row,verify_meta as waterfall_meta
from rail_contract import native_pose as steam_pose,rail_frame_row as steam_row,verify_meta as steam_meta,validate_step as steam_step
from turboprop_contract import digest as aircraft_pose,render_row as aircraft_row,verify_meta as aircraft_meta,verify_step as aircraft_step
from city_bus_contract import digest as city_bus_pose,render_row as city_bus_row,verify_meta as city_bus_meta,verify_step as city_bus_step
from ferry_route_contract import digest as ferry_pose,render_row as ferry_row,verify_meta as ferry_meta,verify_step as ferry_step
from yacht_contract import digest as yacht_pose,render_row as yacht_row,verify_meta as yacht_meta,verify_step as yacht_step
from orbital_visual_contract import digest as orbital_pose,render_row as orbital_row,verify_meta as orbital_meta,verify_step as orbital_step
from bicycle_contract import digest as bike_pose,render_row as bike_row,verify_meta as bike_meta,verify_step as bike_step
from carriage_contract import digest as carriage_pose,render_row as carriage_row,verify_meta as carriage_meta,verify_step as carriage_step
from articulated_truck_contract import digest as hauler_pose,render_row as hauler_row,verify_meta as hauler_meta,verify_step as hauler_step
from ocean_contract import pose as ocean_pose,render_row as ocean_row,verify_meta as ocean_meta
from market_cloth_contract import verify_meta as market_meta,render_row as market_row,verify_boundary as market_boundary
from windmill_contract import verify_meta as windmill_meta,render_row as windmill_row,verify_boundary as windmill_boundary
from autumn_contract import verify_meta as autumn_meta,render_row as autumn_row,verify_boundary as autumn_boundary
from rain_contract import verify_meta as rain_meta,render_row as rain_row,verify_boundary as rain_boundary
from rbc_contract import verify_meta as rbc_meta,render_row as rbc_row,verify_boundary as rbc_boundary
from volcano_contract import verify_meta as volcano_meta,render_row as volcano_row,verify_boundary as volcano_boundary
from medaka_contract import verify_meta as medaka_meta,render_row as medaka_row,verify_boundary as medaka_boundary
ROOT=Path(__file__).resolve().parent
MOTION=ROOT.parent
SIZE=(1080,1920)
FPS=30
def pose_digest(pose):
 if not isinstance(pose,list) or not 100<=len(pose)<=5000 or len(pose)%7 or not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) and v==int(v) for v in pose):raise ValueError('Invalid stationary pose signature')
 return hashlib.sha256(json.dumps([int(v) for v in pose],separators=(',',':')).encode()).hexdigest()
def eligible(q):
 return outdoor_eligible(q)
def world_key(q):
 return route_world_key(q)
def route_url(q,route):
 # Choose the route before evaluating its inputs. A dictionary of eagerly
 # evaluated f-strings would require market-only roles on every other route.
 static={'rocketbox_pickup':'rocketbox_pickup.html','rocketbox_sit':'rocketbox_sit.html','rocketbox_seat':'rocketbox_seat.html','rocketbox_walk':'rocketbox_walk.html','rocketbox':'rocketbox_route.html','stationary':'stationary_route.html','grounded':'grounded_cast.html','procedural':'quality.html','dune':'dune_scene.html'}
 if route=='rocketbox_walk' and q.get('bridge_version'):return 'rocketbox_bridge.html'
 if route in static:return static[route]
 if route=='crowd':return 'crowd_route_scene.html?world='+crowd_world_id(q)
 if route=='city':raise ValueError('City uses its dedicated session')
 if route=='market_cloth':return f'market_cloth_scene.html?seed={q["layout"]}&roles={",".join(q["market_cloth_roles"])}'
 if route=='road_vehicle':return f'road_vehicle_scene.html?seed={q["layout"]}&mode=drive'
 if route=='planet':return f'planet_scene.html?seed={q["layout"]}&preset={q.get("space_preset","terran")}'
 seeded={'medaka':'medaka_native.html','volcano':'volcano_native.html','rbc':'rbc_native.html','alpine_snow':'alpine_native.html','tropical_valley':'tropical_native.html','rain_path':'rain_native.html','autumn':'autumn_native.html','historical_fort':'fort_native.html','historical_library':'historic_library_native.html','windmill':'windmill_scene.html','schwarzschild':'schwarzschild_scene.html','civilian_aircraft':'turboprop_scene.html','city_bus':'city_bus_scene.html','civilian_ferry':'ferry_lab_scene.html','sailing_yacht':'yacht_lab_scene.html','orbital_visual':'orbital_visual_scene.html','bicycle':'bicycle_lab_scene.html','horse_cart':'carriage_lab_scene.html','articulated_truck':'articulated_truck_lab_scene.html','steam_rail':'steam_rail_scene.html','waterfall':'waterfall_scene.html','ocean':'ocean_scene.html','historical':'roamwright_town.html','interior':'interior_scene.html'}
 if route in seeded:return f'{seeded[route]}?seed={q["layout"]}'
 raise ValueError('Unknown local render page route')
def caption_overlay(text,fictional=False,scientific=False):
 # Same clean Hinglish caption convention, lower safe margin + two-three lines.
 W,H=SIZE
 for size in range(64,30,-2):
  font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
  lines=[];line=''
  for w in text.split():
   proposal=(line+' '+w).strip()
   if line and font.getlength(proposal)>875:lines.append(line);line=w
   else:line=proposal
  if line:lines.append(line)
  if len(lines)<=3 and all(font.getlength(l)<=875 for l in lines):break
 else:raise ValueError('Unwrap caption')
 layer=Image.new('RGBA',SIZE,(0,0,0,0));d=ImageDraw.Draw(layer)
 if fictional or scientific:
  label=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34);word='SCIENCE ILLUSTRATION' if scientific else 'KALPANIK DRISHYA';d.rounded_rectangle((58,118,round(90+label.getlength(word)),174),radius=12,fill=(0,0,0,150));d.text((74,128),word,font=label,fill='white')
 # Keep subtitles away from face and Shorts action strip, readable on grass.
 for y in range(1340,1670):
  strength=int(110*max(0,1-abs(y-1510)/170))
  d.line((0,y,W,y),fill=(3,8,10,strength))
 for j,line in enumerate(lines):
  y=1510+(j-(len(lines)-1)/2)*(size+10)
  d.text((510,y),line,font=font,fill='#ffd492' if j==len(lines)-1 else 'white',anchor='mm',stroke_width=4,stroke_fill='#10171c')
 return layer
def stationary_landings(plan,reports):
 # Actual physics evidence, never a guessed frame or audible music.
 first={}
 for report in reports:
  if report.get('route')!='stationary':continue
  q=plan[report['shot']];group=q['stationary_group']
  for row in report['stationary_rows']:
   if row['phase']=='LANDING':
    f=report['global_start']+row['frame']-report['world_frame_start']
    first[group]=min(first.get(group,f),f)
 return sorted(first.values())
def rocketbox_steps(plan,reports):
 prev={};events=set()
 for report in sorted(reports,key=lambda r:r['global_start']):
  if report.get('route')!='rocketbox_walk':continue
  q=plan[report['shot']];group=route_world_key(q)
  for row in report['rocketbox_walk_rows']:
   phases={k:v['phase'] for k,v in row['contact'].items()}
   prior=prev.get(group);prev[group]=phases
   if prior and any(prior[k]=='swing' and phases[k]=='contact' for k in phases):events.add(report['global_start']+row['frame']-report['world_frame_start'])
 return sorted(events)
def sfx(plan,out,landings=(),walk_steps=()):
 # Generated wind, brief ground steps and evidenced landings; no music.
 rate=48000;rng=np.random.default_rng(233)
 with wave.open(str(out),'wb') as wav:
  wav.setparams((1,2,rate,0,'NONE','NONE'))
  frame_start=0
  for q in plan:
   t=np.arange(q['frames']*(rate//FPS))/rate
   noise=rng.standard_normal(len(t))
   def low(k):
    c=np.cumsum(np.r_[np.zeros(k),noise]);return (c[k:]-c[:-k])/np.sqrt(k)
   a=np.zeros_like(t) if q.get('fictional_space') or q.get('schwarzschild_route') else low(160)*(.022+.005*np.sin(t*4))
   if q.get('waterfall_route'):a+=low(16)*.075+low(75)*.025
   if (q['scene']=='walk' or q.get('quiet_city') is True) and not q.get('parked') and q.get('rocketbox_version')!='rocketbox-walk-v1':a+=low(49)*.12*np.exp(-17*((t*1.45)%1))
   for footfall in walk_steps:
    dt=t+(frame_start-footfall)/FPS
    a+=low(49)*.105*np.exp(-19*np.maximum(dt,0))*((dt>=0)&(dt<.18))
   for landing in landings:
    dt=t+(frame_start-landing)/FPS
    a+=low(75)*.21*np.exp(-24*np.maximum(dt,0))*((dt>=0)&(dt<.22))
   a*=np.minimum(1,np.minimum(t,t[-1]-t)*25)
   frame_start+=q['frames']
   wav.writeframes((np.tanh(a*1.6)*30000).astype('<i2').tobytes())
def render(plan,out,frame_range=None):
 backend=os.getenv('NEXUS_CAST_BACKEND','procedural')
 if backend not in ('procedural','grounded','interior','planet','crowd','city','dune','historical','stationary','road_vehicle','ocean','waterfall','steam_rail','civilian_aircraft','city_bus','civilian_ferry','sailing_yacht','orbital_visual','bicycle','horse_cart','articulated_truck','market_cloth','rocketbox','rocketbox_walk','rocketbox_seat','rocketbox_sit','rocketbox_pickup','schwarzschild','windmill','historical_fort','historical_library','autumn','rain_path','alpine_snow','tropical_valley','rbc','volcano','medaka','mixed'):raise ValueError('Unknown explicit lab backend')
 if not plan:raise ValueError('Empty plan')
 routes=validate_plan_routes(plan,backend) # fail closed before any rendering
 if sum(q['frames'] for q in plan)>9000:raise ValueError('Quality lab limit 300 seconds')
 total=sum(q['frames'] for q in plan)
 shard=frame_range is not None
 start,end=frame_range if shard else (0,total)
 selected=list(segments(plan,start,end,world_key))
 out.mkdir(parents=True,exist_ok=True);(out/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))
 handler=partial(SimpleHTTPRequestHandler,directory=str(ROOT))
 server=ThreadingHTTPServer(('127.0.0.1',0),handler);port=server.server_address[1]
 thread=Thread(target=server.serve_forever,daemon=True);thread.start()
 origin=f'http://127.0.0.1:{port}/';errors=[];reports=[];cast_hashes={};crowd_hashes={}
 clips=[]
 try:
  with ExitStack() as stack, sync_playwright() as pw:
   city_origin=stack.enter_context(city_server(out)) if any(routes[x['shot']]=='city' for x in selected) else None
   allowed=(origin,city_origin) if city_origin else (origin,)
   kwargs=dict(headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-gpu-sandbox','--mute-audio'])
   if os.getenv('CHROMIUM_PATH'):kwargs['executable_path']=os.environ['CHROMIUM_PATH']
   browser=pw.chromium.launch(**kwargs)
   page=browser.new_page(viewport={'width':SIZE[0],'height':SIZE[1]},device_scale_factor=1)
   page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(allowed) or route.request.url.startswith(('blob:','data:')) else route.abort())
   page.on('pageerror',lambda error:errors.append(str(error)))
   page.on('console',lambda message:errors.append(message.text) if message.type=='error' else None)
   active_route=None;city_meta=None
   for segment in selected:
    j,q,lo,hi,offset=(segment[k] for k in ('shot','q','start','end','offset'))
    route=routes[j];page_key=(route,route_world_key(q) if route in ('rocketbox','rocketbox_walk','rocketbox_seat','rocketbox_sit','rocketbox_pickup','schwarzschild','city_bus','civilian_ferry','sailing_yacht','orbital_visual','bicycle','horse_cart','articulated_truck','windmill','historical_fort','historical_library','autumn','rain_path','alpine_snow','tropical_valley','rbc','volcano','medaka') else crowd_world_id(q) if route=='crowd' else q['stationary_group'] if route=='stationary' else (q['layout'],q['road_vehicle_group']) if route=='road_vehicle' else (q['layout'],q['ocean_group']) if route=='ocean' else (q['layout'],q['waterfall_group']) if route=='waterfall' else (q['layout'],q['rail_group']) if route=='steam_rail' else (q['layout'],q['aircraft_group']) if route=='civilian_aircraft' else (q['layout'],q['market_cloth_group'],tuple(q['market_cloth_roles'])) if route=='market_cloth' else q['layout'] if route in ('interior','planet','city','dune','historical') else None,q.get('space_preset') if route=='planet' else None)
    if page_key!=active_route:
     if route=='city':
      city_meta=setup_city(page,city_origin,q['layout'])
     else:
      href=route_url(q,route)
      page.goto(origin+href,wait_until='domcontentloaded');page.wait_for_function('window.marketReady===true' if route=='market_cloth' else 'window.ready===true',timeout=360000 if route in ('interior','planet','crowd','dune','historical','stationary','road_vehicle','ocean','waterfall','steam_rail','civilian_aircraft','city_bus','civilian_ferry','sailing_yacht','orbital_visual','bicycle','horse_cart','articulated_truck','market_cloth','rocketbox','rocketbox_walk','rocketbox_seat','rocketbox_sit','rocketbox_pickup','windmill','autumn','rain_path','alpine_snow','tropical_valley','rbc','volcano','medaka') else 120000)
     active_route=page_key
    if errors:raise RuntimeError(f'Browser errors: {errors[:3]}')
    key=world_key(q);meta=city_meta if route=='city' else page.evaluate('q=>window.setup(q)',q)
    if route=='road_vehicle':vehicle_meta(meta)
    if route=='ocean':ocean_meta(meta)
    if route=='waterfall':waterfall_meta(meta)
    if route=='schwarzschild':bh_meta(q,meta)
    if route=='steam_rail':steam_meta(meta)
    if route=='rocketbox':rb_meta(q,meta)
    if route=='rocketbox_walk':rbw_meta(q,meta)
    if route=='rocketbox_seat':rbs_meta(q,meta)
    if route=='rocketbox_sit':rbsi_meta(q,meta)
    if route=='rocketbox_pickup':rbp_meta(q,meta)
    if route=='market_cloth':market_meta(q,meta)
    if route=='windmill':windmill_meta(q,meta)
    if route=='autumn':autumn_meta(q,meta)
    if route=='rain_path':rain_meta(q,meta)
    if route=='rbc':rbc_meta(q,meta)
    if route=='volcano':volcano_meta(q,meta)
    if route=='medaka':medaka_meta(q,meta)
    if route=='historical_fort':verify_fort(q,meta)
    if route=='historical_library':verify_library(q,meta)
    if route=='alpine_snow':verify_alpine(q,meta)
    if route=='tropical_valley':verify_tropical(q,meta)
    if route=='civilian_aircraft':aircraft_meta(meta)
    if route=='city_bus':city_bus_meta(meta)
    if route=='civilian_ferry':ferry_meta(meta)
    if route=='sailing_yacht':yacht_meta(meta)
    if route=='orbital_visual':orbital_meta(meta)
    if route=='bicycle':bike_meta(meta)
    if route=='horse_cart':carriage_meta(meta)
    if route=='articulated_truck':hauler_meta(meta)
    if q.get('scenic_forest'):verify_rail(q,meta.get('rail'),meta.get('scenic'))
    verify_scenic_mist(q,meta)
    verify_far_fir(q,meta)
    verify_woodland_dressing(q,meta)
    if q.get('distant_stands'):verify_stands(meta.get('stands'))
    if q.get('distant_relief'):
     ev=meta.get('relief',{});
     if ev.get('reliefGrid')!=[145,141] or ev.get('reliefCell')!=4 or ev.get('reliefIterations')!=12 or not 0<=ev.get('reliefMassError',1)<=.001 or ev.get('reliefMoved',0)<=0 or ev.get('reliefPeakDelta',0)<=0:raise ValueError('Missing validated distant relief evidence')
    if q.get('textured_lead'):
     if meta.get('wardrobeMode')!='textured_full_v1' or meta.get('modelDetail')!='high' or meta.get('outfit') not in ('male_casualsuit01','male_casualsuit03','male_casualsuit05'):raise ValueError('Missing planned textured lead evidence')
    if q.get('tevy_forest') and (meta.get('tevyTrees',0)<100 or meta.get('tevyFerns',0)<25 or meta.get('tevyAnchorError',1)>.026 or meta.get('tevyWindVertices',0)<10000 or len(meta.get('tevyLODs',[]))!=3 or not all(meta['tevyLODs'])):raise ValueError('Missing exact textured forest evidence')
    if q.get('moss_forest') and (meta.get('mossUnderstory',0)<12000 or meta.get('mossGroundSamples',0)<20 or meta.get('mossGroundError',1)>.08):raise ValueError('Missing verified moss understory terrain evidence')
    if route=='stationary' and (meta.get('stationaryBackdropTrees',0)<32 or meta.get('stationaryBackdropGrass',0)<8000 or meta.get('backdropGroundSamples',0)<16 or meta.get('backdropGroundError',1)>.08):raise ValueError('Missing stationary background terrain evidence')
    if q.get('ground_cover')=='curl-v1' and (meta.get('curlGrassBlades',0)<10000 or meta.get('curlGrassGroundSamples',0)<5 or meta.get('curlGrassGroundError',1)>.00002 or meta.get('curlGrassMinClearance',0)<.1799):raise ValueError('Missing exact curled ground cover evidence')
    print(f"Shot {j+1}/{len(plan)}: {q['location']} {q['camera']} original_frames={q['frames']} slice={lo}:{hi} world={meta['world']}",flush=True)
    cap=caption_overlay(q['text'],fictional=route in ('planet','historical','market_cloth','windmill','historical_fort','historical_library','civilian_ferry','sailing_yacht','orbital_visual','bicycle','horse_cart','articulated_truck','autumn','rain_path','alpine_snow','tropical_valley','volcano'),scientific=route in ('schwarzschild','rbc','medaka'));clip=out/f'clip{j:03d}.mp4';clips.append(clip)
    vehicle_previous_pose=vehicle_pose(page.evaluate('n=>window.previousVehicleState(n)',offset+lo-1)) if route=='road_vehicle' and offset+lo>0 else None
    ocean_previous_pose=ocean_pose(page.evaluate('n=>window.previousOceanState(n)',offset+lo-1)) if route=='ocean' and offset+lo>0 else None
    rail_rows=[]
    city_bus_previous_state=page.evaluate('n=>window.previousCityBusState(n)',offset+lo-1) if route=='city_bus' and offset+lo>0 else None
    city_bus_previous_pose=city_bus_pose(city_bus_previous_state) if city_bus_previous_state else None
    city_bus_rows=[]
    ferry_previous_state=page.evaluate('n=>window.previousFerryState(n)',offset+lo-1) if route=='civilian_ferry' and offset+lo>0 else None
    ferry_previous_pose=ferry_pose(ferry_previous_state) if ferry_previous_state else None
    ferry_rows=[]
    yacht_previous_state=page.evaluate('n=>window.previousYachtState(n)',offset+lo-1) if route=='sailing_yacht' and offset+lo>0 else None
    yacht_previous_pose=yacht_pose(yacht_previous_state) if yacht_previous_state else None
    yacht_rows=[]
    orbital_previous_state=page.evaluate('n=>window.previousOrbitalState(n)',offset+lo-1) if route=='orbital_visual' and offset+lo>0 else None
    orbital_previous_pose=orbital_pose(orbital_previous_state) if orbital_previous_state else None
    orbital_rows=[]
    bike_previous_state=page.evaluate('n=>window.previousBikeState(n)',offset+lo-1) if route=='bicycle' and offset+lo>0 else None
    bike_previous_pose=bike_pose(bike_previous_state) if bike_previous_state else None
    bike_rows=[]
    carriage_previous_state=page.evaluate('n=>window.previousCarriageState(n)',offset+lo-1) if route=='horse_cart' and offset+lo>0 else None
    carriage_previous_pose=carriage_pose(carriage_previous_state) if carriage_previous_state else None
    carriage_rows=[]
    hauler_previous_state=page.evaluate('n=>window.previousArticulatedTruckState(n)',offset+lo-1) if route=='articulated_truck' and offset+lo>0 else None
    hauler_previous_pose=hauler_pose(hauler_previous_state) if hauler_previous_state else None
    hauler_rows=[]
    aircraft_previous_state=page.evaluate('n=>window.previousAircraftState(n)',offset+lo-1) if route=='civilian_aircraft' and offset+lo>0 else None
    aircraft_previous_pose=aircraft_pose(aircraft_previous_state) if aircraft_previous_state else None
    aircraft_rows=[]
    bh_previous_state=page.evaluate('([q,n])=>window.previousBlackholeState(q,n)',[q,offset+lo-1]) if route=='schwarzschild' and offset+lo>0 else None
    bh_previous_pose=bh_digest(bh_previous_state,q['layout'],offset+lo-1,q['blackhole_style']) if bh_previous_state else None
    bh_rows=[]
    steam_previous_state=page.evaluate('n=>window.previousRailState(n)',offset+lo-1) if route=='steam_rail' and offset+lo>0 else None
    steam_previous_pose=steam_pose(steam_previous_state) if steam_previous_state else None
    steam_rows=[]
    waterfall_previous_pose=waterfall_pose(page.evaluate('n=>window.previousWaterfallState(n)',offset+lo-1),meta['fallH']) if route=='waterfall' and offset+lo>0 else None
    medaka_previous_pose=medaka_boundary(q,offset+lo-1,page.evaluate('n=>window.medakaPose(n)',offset+lo-1)) if route=='medaka' and offset+lo>0 else None
    medaka_rows=[]
    volcano_previous_pose=volcano_boundary(q,offset+lo-1,page.evaluate('n=>window.volcanoPose(n)',offset+lo-1)) if route=='volcano' and offset+lo>0 else None
    volcano_rows=[]
    rbc_previous_pose=rbc_boundary(q,offset+lo-1,page.evaluate('n=>window.rbcPose(n)',offset+lo-1)) if route=='rbc' and offset+lo>0 else None
    rbc_rows=[]
    rain_previous_pose=rain_boundary(q,offset+lo-1,page.evaluate('n=>window.rainPose(n)',offset+lo-1)) if route=='rain_path' and offset+lo>0 else None
    rain_rows=[]
    autumn_previous_pose=autumn_boundary(q,offset+lo-1,page.evaluate('n=>window.autumnPose(n)',offset+lo-1)) if route=='autumn' and offset+lo>0 else None
    autumn_rows=[]
    windmill_previous_pose=windmill_boundary(q,offset+lo-1,page.evaluate('n=>window.windmillPose(n)',offset+lo-1)) if route=='windmill' and offset+lo>0 else None
    windmill_rows=[];fort_rows=[];library_rows=[];alpine_rows=[];tropical_rows=[]
    market_previous_pose=market_boundary(q,offset+lo-1,page.evaluate('n=>window.marketPose(n)',offset+lo-1)) if route=='market_cloth' and offset+lo>0 else None
    market_rows=[]
    waterfall_rows=[]
    ocean_rows=[]
    vehicle_rows=[]
    rocketbox_previous_pose=rb_pose(page.evaluate('n=>window.previousRocketboxPose(n)',offset+lo-1)) if route=='rocketbox' and offset+lo>0 else None
    rocketbox_rows=[]
    rbw_previous_state=page.evaluate('n=>window.advanceRocketboxWalk(n)',offset+lo-1) if route=='rocketbox_walk' and offset+lo>0 else None
    rbw_previous_pose=rbw_pose(rbw_previous_state['pose']) if rbw_previous_state is not None else None
    rbw_rows=[]
    rbs_previous_state=page.evaluate('n=>window.advanceRocketboxSeat(n)',offset+lo-1) if route=='rocketbox_seat' and offset+lo>0 else None
    rbs_previous_pose=rbs_pose(rbs_previous_state['pose']) if rbs_previous_state is not None else None
    rbs_rows=[]
    rbsi_previous_state=page.evaluate('n=>window.advanceRocketboxSit(n)',offset+lo-1) if route=='rocketbox_sit' and offset+lo>0 else None
    rbsi_previous_pose=rbsi_pose(rbsi_previous_state['pose']) if rbsi_previous_state is not None else None
    rbsi_rows=[]
    rbp_previous_state=page.evaluate('n=>window.advanceRocketboxPickup(n)',offset+lo-1) if route=='rocketbox_pickup' and offset+lo>0 else None
    rbp_previous_pose=rbp_pose(rbp_previous_state['pose']) if rbp_previous_state is not None else None
    rbp_rows=[]
    stationary_previous_pose=None
    if route=='stationary' and offset+lo>0:stationary_previous_pose=pose_digest(page.evaluate('n=>window.previousPose(n)',offset+lo-1))
    encoder=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1080x1920','-framerate','30','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','18','-bf','0','-video_track_timescale','30000','-pix_fmt','yuv420p',str(clip)],stdin=subprocess.PIPE)
    shot_started=time.monotonic();first=None;last=None;motion=[];sole_gaps=[];contacts=0;crowd_spacing=[];gait_speeds=[];gait_min_gaps=[];gait_offsets=[];flight_frames=0;camera_vis=[];stationary_rows=[];camera_prior=None
    try:
     for i in range(lo,hi):
      if route=='city':
       res,jpeg=city_frame(page,i+offset)
       if res['seed']!=q['layout'] or res['frame']!=i+offset:raise ValueError('City world mismatch')
      else:
       res=page.evaluate('([q,i,offset])=>window.drawFrame(q,i,offset)',[q,i,offset]);jpeg=base64.b64decode(res['jpeg'])
      if errors:raise RuntimeError(f'Browser errors: {errors[:3]}')
      if res['actor']!=(q.get('actor_profile') or {}).get('id'):raise ValueError('Actor identity changed')
      if res.get('scenic_mist')!=q.get('scenic_mist'):raise ValueError('Rendered scenic mist version differs from plan')
      if res.get('far_fir')!=q.get('far_fir'):raise ValueError('Rendered distant fir version differs from plan')
      if res.get('woodland_dressing')!=q.get('woodland_dressing') or res.get('woodland_focus')!=q.get('woodland_focus') or res.get('woodland_daylight')!=q.get('woodland_daylight'):raise ValueError('Rendered woodland focus/version differs from plan')
      if q.get('scenic_forest'):
       row=rail_row(res.get('railRow'),i)
       if res.get('railPathHash')!=meta['rail']['railPathHash'] or res.get('view')!=row['eye']:raise ValueError('Rendered camera differs from audited rail')
       if rail_rows:rail_step(rail_rows[-1],row)
       rail_rows.append(row)
      if route=='grounded':
       sha=res.get('modelSha256')
       if not isinstance(sha,str) or len(sha)!=64 or sha!=meta.get('modelSha256'):raise ValueError('Missing or changed actor model hash')
       prior=cast_hashes.setdefault(res['actor'],sha)
       if prior!=sha:raise ValueError('Recast within same story')
       sole=res.get('sole',{})
       if set(sole)!=set(('left','right')):raise ValueError('Missing rendered ground evidence')
       for value in sole.values():
        if value['phase']=='PLANTED':sole_gaps.append(abs(value['minGap']))
       if sole_gaps and max(sole_gaps)>.03:raise ValueError('Planted shoe contact exceeded scene tolerance: '+str(max(sole_gaps)))
       if q.get('gait_track'):
        if res.get('gait')!=q.get('gait','walk') or not 0<=res.get('speed',-1)<=3.85 or not 0<=res.get('trailOffset',1)<.65:raise ValueError('Gait or bounded trail mismatch')
        gait_speeds.append(res['speed']);gait_offsets.append(res['trailOffset']);gait_min_gaps.extend(v['minGap'] for v in sole.values())
        if min(gait_min_gaps)<-.014:raise ValueError('Gait shoe penetrated displayed terrain')
        if all(v['phase']!='PLANTED' and v['minGap']>.015 for v in sole.values()):flight_frames+=1
        # At the actual first/middle/last frame of this rendered range, use
        # the depth buffer to detect hidden lead, not a camera-angle guess.
        if i in (lo,(lo+hi)//2,hi-1):
         v=page.evaluate('window.measureCameraVisibility()')
         if errors or not isinstance(v.get('actorPixels'),int) or v['actorPixels']<35 or not .90<=v.get('ratio',-1)<=1:raise ValueError('Grounded gait subject visibility failed: '+str(v))
         camera_vis.append({'world_frame':offset+i,**v})
       contacts=res.get('contactCount',0)
      if route=='stationary':
       sha=res.get('modelSha256');row=res.get('stationary',{});sole=row.get('sole',{})
       if not isinstance(sha,str) or len(sha)!=64 or sha!=meta.get('modelSha256') or cast_hashes.setdefault(res['actor'],sha)!=sha:raise ValueError('Stationary lead identity changed')
       if row.get('frame')!=offset+i or set(sole)!=set(('left','right')) or not 0<=row.get('speed',1)<=.05 or not 0<=row.get('crouch',-1)<=.83:raise ValueError('Stationary clock/action mismatch')
       gaps=[v['minGap'] for v in sole.values()];planted=[abs(v['minGap']) for v in sole.values() if v['phase']=='PLANTED']
       if min(gaps)<-.014 or max(planted,default=0)>.03 or max((abs(f['gap']) for f in row['fixes']),default=0)>meta['correctionLimit']:raise ValueError('Stationary rendered contact failed')
       stationary_rows.append({'frame':row['frame'],'root':row['position'],'hip_y':row['hip'][1],'speed':row['speed'],'crouch':row['crouch'],'airborne':row['airborne'],'phase':row['phase'],'accepted':row['accepted'],'min_gap':min(gaps),'max_planted':max(planted,default=0),'max_correction':max((abs(f['gap']) for f in row['fixes']),default=0),'pose':pose_digest(res['pose'])})
       if q.get('camera_version')=='director-v1':
        camera_prior=verify_camera(q,i,res.get('cameraProof'),row['position'],camera_prior);stationary_rows[-1]['camera']=res['cameraProof']
       if i in (lo,(lo+hi)//2,hi-1):
        v=page.evaluate('window.measureCameraVisibility()')
        if errors or not isinstance(v.get('actorPixels'),int) or v['actorPixels']<35 or not .90<=v.get('ratio',-1)<=1:raise ValueError('Stationary subject visibility failed: '+str(v))
        camera_vis.append({'world_frame':offset+i,**v})
      if route=='crowd':
       h=res.get('rosterSha256');expected=q['crowd_count']+bool(q.get('actor_profile'))
       if not isinstance(h,str) or len(h)!=64 or h!=meta.get('rosterSha256') or res.get('crowdCount')!=expected or res.get('crowdMinSpacing',0)<.75 or res.get('crowdMaxSoleGap',1)>.035:raise ValueError('Crowd frame evidence failed')
       if crowd_hashes.setdefault(crowd_world_id(q),h)!=h:raise ValueError('Crowd roster identity changed')
       if q.get('actor_profile'):
        sha=res.get('modelSha256')
        if not isinstance(sha,str) or len(sha)!=64 or sha!=meta.get('modelSha256'):raise ValueError('Missing lead identity in crowd')
        if cast_hashes.setdefault(res['actor'],sha)!=sha:raise ValueError('Recast lead in crowd')
       sole_gaps.append(res['crowdMaxSoleGap']);crowd_spacing.append(res['crowdMinSpacing'])
       contacts=res.get('crowdContacts',0)
      if route=='schwarzschild':bh_rows.append(bh_row(q,offset+i,res,meta))
      if route=='waterfall':waterfall_rows.append(waterfall_row(q,offset+i,res,meta))
      if route=='market_cloth':market_rows.append(market_row(q,offset+i,res,meta))
      if route=='windmill':windmill_rows.append(windmill_row(q,offset+i,res,meta))
      if route=='autumn':autumn_rows.append(autumn_row(q,offset+i,res,meta))
      if route=='rain_path':rain_rows.append(rain_row(q,offset+i,res,meta))
      if route=='rbc':rbc_rows.append(rbc_row(q,offset+i,res,meta))
      if route=='volcano':volcano_rows.append(volcano_row(q,offset+i,res,meta))
      if route=='medaka':medaka_rows.append(medaka_row(q,offset+i,res,meta))
      if route=='historical_fort':fort_rows.append(fort_frame(q,i,res))
      if route=='historical_library':library_rows.append(library_frame(q,i,res))
      if route=='alpine_snow':alpine_rows.append(alpine_frame(q,i,res))
      if route=='tropical_valley':tropical_rows.append(tropical_frame(q,i,res))
      if route=='city_bus':
       row=city_bus_row(q,offset+i,res,meta)
       if city_bus_rows:city_bus_step(city_bus_rows[-1]['steps'][-1],row['steps'][0])
       elif city_bus_previous_state:city_bus_step(city_bus_previous_state,row['steps'][0])
       city_bus_rows.append(row)
      if route=='civilian_ferry':
       row=ferry_row(q,offset+i,res,meta)
       if ferry_rows:ferry_step(ferry_rows[-1]['steps'][-1],row['steps'][0])
       elif ferry_previous_state:ferry_step(ferry_previous_state,row['steps'][0])
       ferry_rows.append(row)
      if route=='sailing_yacht':
       row=yacht_row(q,offset+i,res,meta)
       if yacht_rows:yacht_step(yacht_rows[-1]['steps'][-1],row['steps'][0])
       elif yacht_previous_state:yacht_step(yacht_previous_state,row['steps'][0])
       yacht_rows.append(row)
      if route=='orbital_visual':
       row=orbital_row(q,offset+i,res,meta)
       if orbital_rows:orbital_step(orbital_rows[-1]['steps'][-1],row['steps'][0])
       elif orbital_previous_state:orbital_step(orbital_previous_state,row['steps'][0])
       orbital_rows.append(row)
      if route=='bicycle':
       row=bike_row(q,offset+i,res,meta)
       if bike_rows:bike_step(bike_rows[-1]['steps'][-1],row['steps'][0])
       elif bike_previous_state:bike_step(bike_previous_state,row['steps'][0])
       bike_rows.append(row)
      if route=='horse_cart':
       row=carriage_row(q,offset+i,res,meta)
       if carriage_rows:carriage_step(carriage_rows[-1]['steps'][-1],row['steps'][0])
       elif carriage_previous_state:carriage_step(carriage_previous_state,row['steps'][0])
       carriage_rows.append(row)
      if route=='articulated_truck':
       row=hauler_row(q,offset+i,res,meta)
       if hauler_rows:hauler_step(hauler_rows[-1]['steps'][-1],row['steps'][0])
       elif hauler_previous_state:hauler_step(hauler_previous_state,row['steps'][0])
       hauler_rows.append(row)
      if route=='civilian_aircraft':
       row=aircraft_row(q,offset+i,res,meta)
       if aircraft_rows:aircraft_step(aircraft_rows[-1]['steps'][-1],row['steps'][0])
       elif aircraft_previous_state:aircraft_step(aircraft_previous_state,row['steps'][0])
       aircraft_rows.append(row)
      if route=='rocketbox_pickup':
       row=rbp_row(q,i,offset,res,meta)
       if cast_hashes.setdefault(res['actor'],res['modelSha256'])!=res['modelSha256']:raise ValueError('Recast carton pickup actor')
       if rbp_rows:rbp_step(rbp_rows[-1],row)
       elif rbp_previous_state is not None:rbp_step(rbp_previous_state,row)
       rbp_rows.append(row)
      if route=='rocketbox_sit':
       row=rbsi_row(q,i,offset,res,meta)
       if cast_hashes.setdefault(res['actor'],res['modelSha256'])!=res['modelSha256']:raise ValueError('Recast sitting actor')
       if rbsi_rows:rbsi_step(rbsi_rows[-1],row)
       elif rbsi_previous_state is not None:rbsi_step(rbsi_previous_state,row)
       rbsi_rows.append(row)
      if route=='rocketbox_seat':
       row=rbs_row(q,i,offset,res,meta)
       if cast_hashes.setdefault(res['actor'],res['modelSha256'])!=res['modelSha256']:raise ValueError('Recast seated actor')
       if rbs_rows:rbs_step(rbs_rows[-1],row)
       elif rbs_previous_state is not None:rbs_step(rbs_previous_state,row)
       rbs_rows.append(row)
      if route=='rocketbox_walk':
       row=rbw_row(q,i,offset,res,meta)
       if cast_hashes.setdefault(res['actor'],res['modelSha256'])!=res['modelSha256']:raise ValueError('Rocketbox actor recast during walking')
       if rbw_rows:rbw_step(rbw_rows[-1],row)
       elif rbw_previous_state is not None:rbw_step(rbw_previous_state,row)
       rbw_rows.append(row)
      if route=='rocketbox':
       row=rb_row(q,i,offset,res,meta)
       if cast_hashes.setdefault(res['actor'],res['modelSha256'])!=res['modelSha256']:raise ValueError('Rocketbox actor recast')
       rocketbox_rows.append(row)
      if route=='steam_rail':
       row=steam_row(q,offset+i,res,meta)
       if steam_rows:steam_step(steam_rows[-1]['steps'][-1],row['steps'][0])
       elif steam_previous_state:steam_step(steam_previous_state,row['steps'][0])
       steam_rows.append(row)
      if route=='ocean':ocean_rows.append(ocean_row(q,offset+i,res,meta))
      if route=='road_vehicle':vehicle_rows.append(vehicle_row(q,offset+i,res,meta))
      if route=='planet' and (res.get('preset')!=q['space_preset'] or res.get('stats',{}).get('pending')!=0 or res.get('stats',{}).get('planets')!=meta.get('bodies')):raise ValueError('Celestial view/preset mismatch')
      if route=='dune' and (res.get('duneSeed')!=q['layout'] or res.get('clearance',0)<2 or abs(res.get('time',-1)-(i+offset)/30)>1e-7 or res.get('triangles',0)<1000):raise ValueError('Dune seed, camera clearance or clock mismatch')
      if route=='historical' and (res.get('townSeed')!=q['layout'] or res.get('townHouses')!=8 or res.get('townProps')!=4 or abs(res.get('time',-1)-(i+offset)/30)>1e-7 or res.get('triangles',0)<1000):raise ValueError('Historical town route/clock mismatch')
      if route=='interior' and (res.get('room')!=q['interior_kind'] or res.get('clearance',0)<.15):raise ValueError('Interior room or camera mismatch')

      im=Image.open(io.BytesIO(jpeg)).convert('RGB')
      if im.size!=SIZE:raise ValueError(f'Not native 1080x1920: {im.size}')
      if route in ('interior','planet','city','dune','historical','road_vehicle','ocean','waterfall','steam_rail','civilian_aircraft','city_bus','civilian_ferry','sailing_yacht','orbital_visual','bicycle','horse_cart','articulated_truck','market_cloth','rocketbox','rocketbox_walk','rocketbox_seat','rocketbox_sit','rocketbox_pickup','schwarzschild','windmill','historical_fort','historical_library','autumn','rain_path','alpine_snow','tropical_valley','rbc','volcano','medaka') and np.asarray(im.resize((32,32))).std()<4:raise ValueError('Blank scene frame')
      small=np.asarray(im.resize((180,320)),dtype=np.int16)
      if last is not None:motion.append(float(np.mean(np.max(np.abs(small-last),axis=2)>7)))
      last=small
      if i in (lo,(lo+hi)//2,hi-1):
       im.save(out/f'proof_{j:03d}_{i:03d}.jpg',quality=91)
      im.paste(cap,(0,0),cap);encoder.stdin.write(im.tobytes())
      if i%30==0:print(f'  frame={i+1}/{q["frames"]} time={time.monotonic()-shot_started:.1f}s',flush=True)
      if first is None:first=res['pos']
     encoder.stdin.close()
     if encoder.wait():raise RuntimeError('FFmpeg shot failed')
    except BaseException:
     try:encoder.stdin.close()
     except (BrokenPipeError,OSError):pass
     if encoder.poll() is None:encoder.terminate()
     encoder.wait();raise
    report={'shot':j,'route':route,'frames':hi-lo,'original_frames':q['frames'],'shot_start':lo,'shot_end':hi,'global_start':segment['global_start'],'global_end':segment['global_end'],'world_offset':offset,'world_frame_start':offset+lo,'world_frame_end':offset+hi,'actor':meta.get('actor'),'world':meta['world'],'first_position':first,'last_position':res['pos'],'mean_moving_pixels_pct':round(100*np.mean(motion),3) if motion else None,'runtime_seconds':round(time.monotonic()-shot_started,2),'trees':meta.get('trees'),'grass':meta.get('grass'),'rocks':meta.get('rocks'),'rock_generation_retry_count':meta.get('rockFailures')}
    if route=='schwarzschild':report.update(blackhole_meta=meta,blackhole_rows=bh_rows,blackhole_previous_pose=bh_previous_pose,illustration=True)
    if route=='waterfall':report.update(waterfall_meta=meta,waterfall_rows=waterfall_rows,waterfall_previous_pose=waterfall_previous_pose)
    if route=='market_cloth':report.update(market_meta=meta,market_rows=market_rows,market_previous_pose=market_previous_pose,fictional=True)
    if route=='windmill':report.update(windmill_meta=meta,windmill_rows=windmill_rows,windmill_previous_pose=windmill_previous_pose,fictional=True)
    if route=='autumn':report.update(autumn_meta=meta,autumn_rows=autumn_rows,autumn_previous_pose=autumn_previous_pose,fictional=True)
    if route=='rain_path':report.update(rain_meta=meta,rain_rows=rain_rows,rain_previous_pose=rain_previous_pose,fictional=True)
    if route=='rbc':report.update(rbc_meta=meta,rbc_rows=rbc_rows,rbc_previous_pose=rbc_previous_pose,illustration=True)
    if route=='volcano':report.update(volcano_meta=meta,volcano_rows=volcano_rows,volcano_previous_pose=volcano_previous_pose,fictional=True)
    if route=='medaka':report.update(medaka_meta=meta,medaka_rows=medaka_rows,medaka_previous_pose=medaka_previous_pose,illustration=True)
    if route=='historical_fort':report.update(fort_meta=meta,fort_rows=fort_rows,fictional=True)
    if route=='historical_library':report.update(library_meta=meta,library_rows=library_rows,fictional=True)
    if route=='alpine_snow':report.update(alpine_meta=meta,alpine_rows=alpine_rows,fictional=True)
    if route=='tropical_valley':report.update(tropical_meta=meta,tropical_rows=tropical_rows,fictional=True)
    if route=='steam_rail':report.update(steam_meta=meta,steam_rows=steam_rows,steam_previous_pose=steam_previous_pose)
    if route=='rocketbox':report.update(modelSha256=meta['modelSha256'],rocketbox_meta=meta,rocketbox_rows=rocketbox_rows,rocketbox_previous_pose=rocketbox_previous_pose)
    if route=='rocketbox_pickup':report.update(modelSha256=meta['modelSha256'],rocketbox_pickup_meta=meta,rocketbox_pickup_rows=rbp_rows,rocketbox_pickup_previous_pose=rbp_previous_pose)
    if route=='rocketbox_sit':report.update(modelSha256=meta['modelSha256'],rocketbox_sit_meta=meta,rocketbox_sit_rows=rbsi_rows,rocketbox_sit_previous_pose=rbsi_previous_pose)
    if route=='rocketbox_seat':report.update(modelSha256=meta['modelSha256'],rocketbox_seat_meta=meta,rocketbox_seat_rows=rbs_rows,rocketbox_seat_previous_pose=rbs_previous_pose)
    if route=='rocketbox_walk':
     audit=rbw_audit(page.evaluate('window.rocketboxWalkAudit()'),rbw_rows[-1],meta)
     report.update(modelSha256=meta['modelSha256'],rocketbox_walk_meta=meta,rocketbox_walk_rows=rbw_rows,rocketbox_walk_previous_pose=rbw_previous_pose,rocketbox_walk_audit=audit)
    if route=='civilian_aircraft':report.update(aircraft_meta=meta,aircraft_rows=aircraft_rows,aircraft_previous_pose=aircraft_previous_pose)
    if route=='city_bus':report.update(city_bus_meta=meta,city_bus_rows=city_bus_rows,city_bus_previous_pose=city_bus_previous_pose)
    if route=='civilian_ferry':report.update(ferry_meta=meta,ferry_rows=ferry_rows,ferry_previous_pose=ferry_previous_pose)
    if route=='sailing_yacht':report.update(yacht_meta=meta,yacht_rows=yacht_rows,yacht_previous_pose=yacht_previous_pose)
    if route=='orbital_visual':report.update(orbital_meta=meta,orbital_rows=orbital_rows,orbital_previous_pose=orbital_previous_pose)
    if route=='bicycle':report.update(bike_meta=meta,bike_rows=bike_rows,bike_previous_pose=bike_previous_pose)
    if route=='horse_cart':report.update(carriage_meta=meta,carriage_rows=carriage_rows,carriage_previous_pose=carriage_previous_pose)
    if route=='articulated_truck':report.update(hauler_meta=meta,hauler_rows=hauler_rows,hauler_previous_pose=hauler_previous_pose)
    if route=='ocean':report.update(boatSha=meta['boatSha'],wave_count=meta['wave_count'],significantHeight=meta['significantHeight'],vertices=meta['vertices'],ocean_rows=ocean_rows,ocean_previous_pose=ocean_previous_pose)
    if route=='road_vehicle':report.update(vehicleSha=meta['vehicleSha'],vehicleSource=meta['vehicleSource'],roadProbes=meta['roadProbes'],continuationProbes=meta['continuationProbes'],vehicle_rows=vehicle_rows,vehicle_previous_pose=vehicle_previous_pose)
    if route=='stationary':report.update(modelSha256=meta['modelSha256'],stationary_rows=stationary_rows,stationary_visibility_samples=camera_vis,stationary_previous_pose=stationary_previous_pose,correctionLimit=meta['correctionLimit'],**{k:meta[k] for k in ('stationaryBackdropTrees','stationaryBackdropGrass','backdropGroundSamples','backdropGroundError','tevyTrees','tevyFerns','tevyLODs','tevyTriangles','tevyWindVertices','tevyAnchorError','tevyExactTerrainDelta','tevySpecies')})
    if q.get('ground_cover')=='curl-v1':report.update(**{k:meta[k] for k in ('curlGrassBlades', 'curlGrassTiles', 'curlGrassGroundSamples', 'curlGrassGroundError', 'curlGrassMinClearance', 'curlGrassBackdropBlades', 'curlGrassRejected')})
    if route=='crowd':report.update(rosterSha256=meta['rosterSha256'],crowdCount=meta['crowdCount'],modelSha256=meta.get('modelSha256'),crowd_min_spacing=min(crowd_spacing),crowd_max_planted_sole_abs_m=max(sole_gaps),crowd_contacts=contacts)
    if route=='dune':report.update(duneSeed=meta['duneSeed'],dune_time=res['time'],dune_clearance=res['clearance'],dune_triangles=res['triangles'],dune_height_span=res['heightSpan'])
    if route=='city':report.update(citySeed=meta['citySeed'],city_clock=res['clock'],city_collisions=0,city_triangles=res['renderInfo']['triangles'])
    if route=='planet':report.update(preset=q['space_preset'],celestial_bodies=meta.get('bodies'),fictional=True)
    if route=='historical':report.update(townSeed=meta['townSeed'],town_houses=meta['townHouses'],town_props=meta['townProps'],town_footprints=meta['footprints'],town_door_error_m=meta['maxDoorError'],town_house_gap_m=meta['minHouseGap'],town_door_clearance_m=meta['minDoorClearance'],town_barrel_error_m=meta['barrelError'],town_time=res['time'],fictional=True)
    if route=='interior':report.update(room=q['interior_kind'],camera_clearance_m=res['clearance'])
    if route=='grounded':
     report.update(modelSha256=meta['modelSha256'],planted_sole_samples=len(sole_gaps),max_planted_sole_abs_m=max(sole_gaps) if sole_gaps else None,contact_count=contacts)
     if q.get('tevy_forest'):report.update(**{k:meta[k] for k in ('tevyTrees','tevyFerns','tevyLODs','tevyTriangles','tevyWindVertices','tevyAnchorError','tevyExactTerrainDelta','tevySpecies')})
     if q.get('moss_forest'):report.update(mossUnderstory=meta['mossUnderstory'],mossGroundSamples=meta['mossGroundSamples'],mossGroundError=meta['mossGroundError'])
     if q.get('gait_track'):report.update(gait=q.get('gait','walk'),gait_speed_start=gait_speeds[0],gait_speed_end=gait_speeds[-1],gait_speed_max=max(gait_speeds),gait_min_sole_gap=min(gait_min_gaps),gait_max_trail_offset=max(gait_offsets),gait_flight_frames=flight_frames,gait_visibility_samples=camera_vis,gait_min_visibility=min(v['ratio'] for v in camera_vis))
    if q.get('textured_lead'):report.update(wardrobeMode=meta['wardrobeMode'],modelDetail=meta['modelDetail'],outfit=meta['outfit'])
    if q.get('scenic_forest'):report.update(scenic_forest=q['scenic_forest'],landscape_camera=q['landscape_camera'],scenic=meta['scenic'],rail=meta['rail'],rail_rows=rail_rows)
    if q.get('scenic_mist'):report.update(scenic_mist=q['scenic_mist'],mist=meta['mist'])
    if q.get('far_fir'):report.update(far_fir=q['far_fir'],fir=meta['fir'])
    if q.get('woodland_dressing'):report.update(woodland_dressing=q['woodland_dressing'],woodland_focus=q['woodland_focus'],dressing=meta['dressing'])
    if q.get('woodland_daylight'):report.update(woodland_daylight=q['woodland_daylight'])
    if q.get('distant_stands'):report.update(distant_stands=q['distant_stands'],stands=meta['stands'])
    if q.get('distant_relief'):report.update(distant_relief=q['distant_relief'],relief=meta['relief'])
    reports.append(report);print(report,flush=True)
    (out/'quality_manifest.json').write_text(json.dumps({'status':'partial','fps':FPS,'size':SIZE,'shots':reports},indent=2))
   browser.close()
  # All clips have identical encoding parameters. Concat video and attach SFX.
  listing=out/'clips.txt';listing.write_text(''.join(f"file '{p.name}'\n" for p in clips))
  result=out/('Nexus_Quality_Shard.mp4' if shard else 'Nexus_Quality_Lab.mp4')
  command=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing)]
  if shard:command+=['-an','-c:v','copy']
  else:
   sfx(plan,out/'fx.wav',stationary_landings(plan,reports),rocketbox_steps(plan,reports))
   command+=['-i',str(out/'fx.wav'),'-c:v','copy','-c:a','aac','-b:a','160k']
  subprocess.run(command+['-movflags','+faststart',str(result)],check=True)
  probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(result)]))
  vs=next(s for s in probe['streams'] if s['codec_type']=='video');audio=next((s for s in probe['streams'] if s['codec_type']=='audio'),None)
  expected=end-start
  if (vs['width'],vs['height'])!=SIZE or vs['avg_frame_rate']!='30/1' or int(vs['nb_frames'])!=expected:raise ValueError('Output size/fps/frames mismatch')
  if shard and audio is not None:raise ValueError('Shard must be silent until final concat')
  if not shard and (audio is None or abs(float(vs['duration'])-float(audio['duration']))>.05):raise ValueError('Final output audio sync mismatch')
  subprocess.run(['ffmpeg','-v','error','-i',str(result),'-f','null','-'],check=True)
  (out/'quality_manifest.json').write_text(json.dumps({'status':'shard_rendered_lab' if shard else 'rendered_lab_not_production_approved','fps':FPS,'size':SIZE,'frames':expected,'duration':expected/30,'start':start,'end':end,'plan_id':plan_id(plan),'backend':backend,'audio':'silent shard' if shard else 'original procedural SFX only','shots':reports},indent=2))
  print('LAB OUTPUT:',result,flush=True)
 finally:
  server.shutdown();server.server_close()
if __name__=='__main__':
 plan_path=Path(sys.argv[1]) if len(sys.argv)>1 else MOTION/'output/plan.json'
 output=Path(sys.argv[2]) if len(sys.argv)>2 else MOTION/'output/quality_lab'
 render(json.loads(plan_path.read_text()),output,tuple(map(int,sys.argv[3:5])) if len(sys.argv)==5 else None)
