"""Explicit lab-only routing; never replace an unsupported story with random visuals."""
from scenic_mist_contract import validate_scenic_mist
from bridge_selector import verify_group as verify_bridge_group
from walk_alias_selector import ALIAS_FLAGS as WALK_ALIAS_FLAGS,verify_group as verify_walk_alias_group
from far_fir_contract import validate_far_fir
from woodland_dressing_contract import validate_woodland_dressing
from rocketbox_backdrop_contract import validate_tag as validate_backdrop_tag
from fort_contract import eligible as fort_eligible, VERSION as FORT_VERSION
from historic_library_contract import eligible as library_eligible, VERSION as LIBRARY_VERSION
from alpine_contract import eligible as alpine_eligible, VERSION as ALPINE_VERSION
from tropical_contract import eligible as tropical_eligible, VERSION as TROPICAL_VERSION
from rocketbox_contract import eligible as rocketbox_eligible, world_key as rocketbox_world_key, validate_story_identity
from rocketbox_walk_contract import eligible_walk as rb_walk_eligible, WALK_VERSION
from rocketbox_seat_contract import eligible_seat as rb_seat_eligible,SEAT_VERSION
from rocketbox_sit_contract import eligible_sit as rb_sit_eligible,SIT_VERSION
from rocketbox_pickup_contract import eligible_pickup as rb_pickup_eligible,PICKUP_VERSION
from market_cloth_selector import market_eligible
from windmill_selector import windmill_eligible
from autumn_selector import eligible as autumn_eligible
from rain_selector import eligible as rain_eligible
from rbc_selector import eligible as rbc_eligible
from volcano_selector import eligible as volcano_eligible
from medaka_selector import eligible as medaka_eligible
def interior_eligible(q):
    return (q.get('scene')=='room' and q.get('location')=='room' and q.get('interior_kind') in ('kitchen','gallery','hall') and q.get('coastal_interior') is True and q.get('light')=='day' and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and isinstance(q.get('frames'),int) and q['frames']>0)
def planet_eligible(q):
    return (q.get('scene')=='space' and q.get('location')=='space' and q.get('fictional_space') is True and q.get('space_preset') in ('terran','ringed','sun','orbit') and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and isinstance(q.get('frames'),int) and q['frames']>0)
def dune_eligible(q):
    return (q.get('scene')=='desert' and q.get('location')=='desert' and q.get('dune_illustration') is True and q.get('light')=='twilight' and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and 0<=q['layout']<=0xffffffff and isinstance(q.get('frames'),int) and 1<=q['frames']<=180)
def city_eligible(q):
    return (q.get('scene')=='city' and q.get('location')=='city' and q.get('quiet_city') is True and q.get('light')=='twilight' and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and 0<=q['layout']<=0xffffffff and isinstance(q.get('frames'),int) and 1<=q['frames']<=120)
def historical_eligible(q):
    return (q.get('scene')=='city' and q.get('location')=='city' and q.get('historical_town') is True and q.get('light')=='day' and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and 0<=q['layout']<=0xffffffff and isinstance(q.get('frames'),int) and 1<=q['frames']<=120)
def crowd_eligible(q):
    return (q.get('gait')!='run' and not q.get('gait_track') and q.get('scene')=='walk' and q.get('crowd_terrain_explicit') is True and q.get('location') in ('forest','mountain') and q.get('light') in ('day','twilight') and not q.get('wet') and not q.get('parked') and isinstance(q.get('crowd_count'),int) and 2<=q['crowd_count']<=32 and isinstance(q.get('layout'),int) and isinstance(q.get('frames'),int) and 1<=q['frames']<=150 and (q.get('actor_profile') is None or adult(q)))
def outdoor_eligible(q):
    if q.get('bicycle_route') or q.get('carriage_route') or q.get('articulated_truck_route'):return False
    return ((q.get('gait')!='run' or (q.get('actor_profile') is not None and q.get('scene')=='walk' and not q.get('parked'))) and q.get('scene') in ('walk','forest','mountain','road') and q.get('location') in ('forest','mountain') and q.get('light') in ('day','twilight') and not q.get('wet') and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and isinstance(q.get('frames'),int) and q['frames']>0 and (q['scene']!='walk' or bool((q.get('actor_profile') or {}).get('id'))))
def adult(q):
    a=q.get('actor_profile')
    return bool(a and a.get('age',0)>=18 and a.get('wardrobe')=='modern_neutral')
def stationary_eligible(q):
    return (q.get('scene')=='forest' and q.get('location')=='forest' and q.get('light')=='day' and not q.get('wet') and q.get('parked') is True and q.get('crowd_count')==0 and adult(q) and q.get('textured_lead') is True and q.get('tevy_forest') is True and 1.45<=q['actor_profile'].get('height_m',0)<=1.95 and q['actor_profile'].get('appearance_version')=='clear-eyes-v1' and q.get('stationary_version') in ('backdrop-v1','backdrop-v2') and q.get('camera_version') in (None,'director-v1') and (q.get('camera_version') is None or q.get('ground_cover')=='curl-v1') and q.get('ground_cover') in (None,'curl-v1') and (q.get('ground_cover') is None or q.get('stationary_version')=='backdrop-v2') and isinstance(q.get('stationary_group'),int) and isinstance(q.get('stationary_frames'),int) and 60<=q['stationary_frames']<=240 and isinstance(q.get('layout'),int) and isinstance(q.get('frames'),int) and q['frames']>0 and not q.get('gait_track') and not q.get('gait'))
def relief_eligible(q):
    return outdoor_eligible(q) and q.get('location')=='mountain' and q.get('scene') in ('mountain','forest','road') and q.get('actor_profile') is None and q.get('light')=='day' and q.get('distant_relief')=='thermal-slope-v1'
def paved_vehicle_eligible(q):
    return q.get('scene')=='truck' and q.get('location')=='mountain' and q.get('road_vehicle')=='evsedan24-v1' and q.get('road_vehicle_mode')=='drive' and isinstance(q.get('road_vehicle_group'),int) and q['road_vehicle_group']>=0 and q.get('light')=='day' and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and 0<=q['layout']<=0xffffffff and isinstance(q.get('frames'),int) and 1<=q['frames']<=151
def coastal_ocean_eligible(q):
    return q.get('scene')=='ship' and q.get('location')=='sea' and q.get('ocean_route')=='fishing-boat-v1' and isinstance(q.get('ocean_group'),int) and q['ocean_group']>=0 and q.get('light')=='day' and q.get('action')=='default' and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and 0<=q['layout']<=0xffffffff and isinstance(q.get('frames'),int) and 1<=q['frames']<=151
def waterfall_eligible(q):
    return q.get('scene')=='waterfall' and q.get('location')=='mountain' and q.get('waterfall_route')=='mountain-fall-v1' and isinstance(q.get('waterfall_group'),int) and q['waterfall_group']>=0 and q.get('light')=='day' and q.get('action')=='default' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and 0<=q['layout']<=0xffffffff and isinstance(q.get('frames'),int) and 1<=q['frames']<=151
def steam_rail_eligible(q):
    return q.get('scene')=='wheel' and q.get('location')=='mountain' and q.get('steam_rail')=='mountain-steam-v1' and isinstance(q.get('rail_group'),int) and not isinstance(q['rail_group'],bool) and q['rail_group']>=0 and q.get('light')=='day' and q.get('action')=='default' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and 0<=q['layout']<=0xffffffff and isinstance(q.get('frames'),int) and 1<=q['frames']<=151
def bicycle_eligible(q):
    return q.get('scene')=='road' and q.get('location')=='mountain' and q.get('bicycle_route')=='generic-female-cyclist-v1' and type(q.get('bicycle_group')) is int and q['bicycle_group']>=0 and q.get('light')=='day' and q.get('action')=='default' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=151
def horse_cart_eligible(q):
    return q.get('scene')=='road' and q.get('location')=='mountain' and q.get('carriage_route')=='generic-wooden-horse-cart-v1' and type(q.get('carriage_group')) is int and q['carriage_group']>=0 and q.get('light')=='day' and q.get('action')=='default' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=151
def articulated_truck_eligible(q):
    return q.get('scene')=='truck' and q.get('location')=='mountain' and q.get('articulated_truck_route')=='generic-articulated-hauler-v1' and type(q.get('articulated_truck_group')) is int and q['articulated_truck_group']>=0 and q.get('light')=='day' and q.get('action')=='default' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=151
def civilian_ferry_eligible(q):
    return q.get('scene')=='ship' and q.get('location')=='sea' and q.get('civilian_ferry')=='car-ferry-v1' and type(q.get('ferry_group')) is int and q['ferry_group']>=0 and q.get('light')=='day' and q.get('action')=='default' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=151
def sailing_yacht_eligible(q):
    return q.get('scene')=='ship' and q.get('location')=='sea' and q.get('sailing_yacht')=='sailing-yacht-v1' and type(q.get('yacht_group')) is int and q['yacht_group']>=0 and q.get('light')=='day' and q.get('action')=='default' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=151
def orbital_visual_eligible(q):
    return q.get('scene')=='satellite' and q.get('location')=='space' and q.get('orbital_visual')=='fictional-civilian-satellite-v1' and type(q.get('orbital_group')) is int and q['orbital_group']>=0 and q.get('action')=='default' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=151
def city_bus_eligible(q):
    return q.get('scene')=='truck' and q.get('location')=='city' and q.get('city_bus')=='non-step-city-bus-v1' and type(q.get('bus_group')) is int and q['bus_group']>=0 and q.get('light')=='day' and q.get('action')=='default' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=151
def civilian_aircraft_eligible(q):
    return q.get('scene')=='plane' and q.get('location')=='mountain' and q.get('civilian_aircraft')=='regional-turboprop-v1' and isinstance(q.get('aircraft_group'),int) and not isinstance(q['aircraft_group'],bool) and q['aircraft_group']>=0 and q.get('light')=='day' and q.get('action')=='default' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and isinstance(q.get('layout'),int) and 0<=q['layout']<=0xffffffff and isinstance(q.get('frames'),int) and 1<=q['frames']<=151
def schwarzschild_eligible(q):
    return q.get('scene')=='blackhole' and q.get('location')=='space' and q.get('schwarzschild_route')=='schwarzschild-disk-v1' and type(q.get('blackhole_group')) is int and q['blackhole_group']>=0 and q.get('blackhole_style') in ('push','arc','pull') and q.get('action')=='default' and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=180
def resolve_route(q,backend):
    if any(q.get(k) is not None for k in WALK_ALIAS_FLAGS) and q.get('rocketbox_version')!=WALK_VERSION:raise ValueError('Unrequested woodland walk alias marker')
    if any(q.get(k) is not None for k in WALK_ALIAS_FLAGS) and not (backend in ('mixed','rocketbox_walk') and rb_walk_eligible(q)):
        raise ValueError('Unsupported exact woodland walk alias')
    if any(q.get(k) is not None for k in ('medaka_route','medaka_group')):
        if backend in ('mixed','medaka') and medaka_eligible(q):return 'medaka'
        raise ValueError('Unsupported exact medaka freshwater macro route')
    if (q.get('bridge_version') is not None or q.get('bridge_clause') is not None) and q.get('rocketbox_version')!=WALK_VERSION:raise ValueError('Unrequested bridge route marker')
    if q.get('tropical_version') is not None or q.get('tropical_fictional') is not None:
        if backend in ('mixed','tropical_valley') and tropical_eligible(q) and q.get('tropical_version')==TROPICAL_VERSION and q.get('tropical_fictional') is True:return 'tropical_valley'
        raise ValueError('Unsupported fictional tropical panorama')
    if q.get('library_version') is not None or q.get('library_fictional') is not None:
        if backend in ('mixed','historical_library') and library_eligible(q) and q.get('library_version')==LIBRARY_VERSION and q.get('library_fictional') is True:return 'historical_library'
        raise ValueError('Unsupported fictional historic library')
    if q.get('alpine_version') is not None or q.get('alpine_fictional') is not None:
        if backend in ('mixed','alpine_snow') and alpine_eligible(q) and q.get('alpine_version')==ALPINE_VERSION and q.get('alpine_fictional') is True:return 'alpine_snow'
        raise ValueError('Unsupported fictional alpine panorama')
    validate_scenic_mist(q,backend)
    validate_far_fir(q,backend)
    validate_woodland_dressing(q,backend)
    validate_backdrop_tag(q)
    if q.get('fort_version') is not None or q.get('fort_fictional') is not None or q.get('fort_alias') is not None:
        if backend in ('mixed','historical_fort') and fort_eligible(q) and q.get('fort_version')==FORT_VERSION and q.get('fort_fictional') is True:return 'historical_fort'
        raise ValueError('Unsupported fictional historical fort')
    if any(q.get(k) is not None for k in ('schwarzschild_route','blackhole_group','blackhole_style')):
        if backend in ('mixed','schwarzschild') and schwarzschild_eligible(q):return 'schwarzschild'
        raise ValueError('Unsupported generic Schwarzschild disk illustration')
    if q.get('rocketbox_version') is not None:
        if q.get('rocketbox_version')==PICKUP_VERSION:
            if backend in ('rocketbox_pickup','mixed') and rb_pickup_eligible(q):return 'rocketbox_pickup'
            raise ValueError('Unsupported exact M01 carton pickup')
        if q.get('rocketbox_version')==SIT_VERSION:
            if backend in ('rocketbox_sit','mixed') and rb_sit_eligible(q):return 'rocketbox_sit'
            raise ValueError('Unsupported exact male sit transition')
        if q.get('rocketbox_version')==SEAT_VERSION:
            if backend in ('rocketbox_seat','mixed') and rb_seat_eligible(q):return 'rocketbox_seat'
            raise ValueError('Unsupported exact already seated route')
        if q.get('rocketbox_version')==WALK_VERSION:
            if backend in ('rocketbox_walk','mixed') and rb_walk_eligible(q):return 'rocketbox_walk'
            raise ValueError('Unsupported exact dry woodland walking route')
        if backend in ('rocketbox','mixed') and rocketbox_eligible(q):return 'rocketbox'
        raise ValueError('Unsupported stationary Rocketbox gesture route')
    if any(q.get(k) is not None for k in ('volcano_route','volcano_group')):
        if backend in ('mixed','volcano') and volcano_eligible(q):return 'volcano'
        raise ValueError('Unsupported fictional volcanic eruption illustration')
    if any(q.get(k) is not None for k in ('rbc_route','rbc_group')):
        if backend in ('mixed','rbc') and rbc_eligible(q):return 'rbc'
        raise ValueError('Unsupported generic nonclinical scientific RBC model')
    if any(q.get(k) is not None for k in ('rain_route','rain_group')):
        if backend in ('mixed','rain_path') and rain_eligible(q):return 'rain_path'
        raise ValueError('Unsupported generic gentle rainy woodland path')
    if any(q.get(k) is not None for k in ('autumn_route','autumn_group')):
        if backend in ('mixed','autumn') and autumn_eligible(q):return 'autumn'
        raise ValueError('Unsupported generic autumn leaf fall route')
    if any(q.get(k) is not None for k in ('windmill_route','windmill_group')):
        if backend in ('mixed','windmill') and windmill_eligible(q):return 'windmill'
        raise ValueError('Unsupported historical windmill mechanism')
    if any(q.get(k) is not None for k in ('market_cloth_route','market_cloth_roles','market_cloth_group')):
        if backend in ('mixed','market_cloth') and market_eligible(q):return 'market_cloth'
        raise ValueError('Unsupported fictional historical market cloth route')
    if q.get('bicycle_route') is not None or q.get('bicycle_group') is not None:
        if backend in ('mixed','bicycle') and bicycle_eligible(q):return 'bicycle'
        raise ValueError('Unsupported standalone generic cyclist route')
    if q.get('carriage_route') is not None or q.get('carriage_group') is not None:
        if backend in ('mixed','horse_cart') and horse_cart_eligible(q):return 'horse_cart'
        raise ValueError('Unsupported standalone generic horse cart route')
    if q.get('articulated_truck_route') is not None or q.get('articulated_truck_group') is not None:
        if backend in ('mixed','articulated_truck') and articulated_truck_eligible(q):return 'articulated_truck'
        raise ValueError('Unsupported standalone generic articulated hauler route')
    if q.get('civilian_ferry') is not None or q.get('ferry_group') is not None:
        if backend in ('mixed','civilian_ferry') and civilian_ferry_eligible(q):return 'civilian_ferry'
        raise ValueError('Unsupported generic calm daylight ferry route')
    if q.get('sailing_yacht') is not None or q.get('yacht_group') is not None:
        if backend in ('mixed','sailing_yacht') and sailing_yacht_eligible(q):return 'sailing_yacht'
        raise ValueError('Unsupported generic calm daylight yacht route')
    if q.get('orbital_visual') is not None or q.get('orbital_group') is not None:
        if backend in ('mixed','orbital_visual') and orbital_visual_eligible(q):return 'orbital_visual'
        raise ValueError('Unsupported exact fictional civilian orbital illustration')
    if q.get('city_bus') is not None or q.get('bus_group') is not None:
        if backend in ('mixed','city_bus') and city_bus_eligible(q):return 'city_bus'
        raise ValueError('Unsupported generic city bus route')
    if q.get('civilian_aircraft') is not None or q.get('aircraft_group') is not None:
        if backend in ('mixed','civilian_aircraft') and civilian_aircraft_eligible(q):return 'civilian_aircraft'
        raise ValueError('Unsupported civilian regional turboprop flight route')
    if q.get('steam_rail') is not None or q.get('rail_group') is not None:
        if backend in ('mixed','steam_rail') and steam_rail_eligible(q):return 'steam_rail'
        raise ValueError('Unsupported generic straight mountain steam railway route')
    if q.get('waterfall_route') is not None or q.get('waterfall_group') is not None:
        if backend in ('mixed','waterfall') and waterfall_eligible(q):return 'waterfall'
        raise ValueError('Unsupported generic mountain waterfall route')
    if q.get('landscape_camera') is not None or q.get('scenic_forest') is not None:
        if q.get('landscape_camera')!='arc-distance-v1' or q.get('scenic_forest')!='tevy-stands-v1' or q.get('distant_stands')!='temperate-stand-v1' or not relief_eligible(q) or backend not in ('mixed','procedural') or q.get('camera') not in ('push','arc','pull') or not 1<=q.get('frames',0)<=900:raise ValueError('Unverified scenic aerial forest route')
    if q.get('distant_stands') is not None and (q['distant_stands']!='temperate-stand-v1' or not relief_eligible(q) or backend not in ('mixed','procedural')):raise ValueError('Unverified temperate mountain stands')
    if q.get('ocean_route') is not None or q.get('ocean_group') is not None:
        if backend in ('mixed','ocean') and coastal_ocean_eligible(q):return 'ocean'
        raise ValueError('Unsupported coastal fishing route')
    if any(q.get(k) is not None for k in ('road_vehicle','road_vehicle_group','road_vehicle_mode')):
        if backend in ('mixed','road_vehicle') and paved_vehicle_eligible(q):return 'road_vehicle'
        raise ValueError('Unsupported civilian paved vehicle route')
    if q.get('distant_relief') is not None and (backend not in ('mixed','procedural') or not relief_eligible(q)):raise ValueError('Unverified distant relief route')
    if q.get('stationary_track') is not None or q.get('stationary_group') is not None:
        if backend in ('mixed','stationary') and stationary_eligible(q):return 'stationary'
        raise ValueError('Unsupported stationary action route')

    if q.get('moss_forest') and (not q.get('tevy_forest') or not q.get('gait_track') or q.get('location')!='forest'):raise ValueError('Moss forest is verified only for a textured solo gait world')
    if q.get('tevy_forest') and (backend not in ('mixed','grounded') or q.get('location')!='forest' or not outdoor_eligible(q) or not adult(q)):raise ValueError('Textured forest kit is verified only with solo adult forest route')
    if q.get('gait')=='run' and (backend not in ('mixed','grounded') or not outdoor_eligible(q) or not adult(q) or not q.get('gait_track')):raise ValueError('Running is only verified for a solo adult on a bounded dry trail')
    if q.get('gait_camera_version') is not None and (q.get('gait_camera_version')!='clearance-v1' or not q.get('gait_track')):raise ValueError('Unknown or unpaired gait camera contract')
    if q.get('gait_track') and (not outdoor_eligible(q) or not adult(q) or q.get('scene')!='walk' or q.get('parked')):raise ValueError('Unexpected gait-track route')
    if backend=='dune' and dune_eligible(q):return 'dune'
    if backend=='city' and city_eligible(q):return 'city'
    if backend=='historical' and historical_eligible(q):return 'historical'
    if backend=='crowd' and crowd_eligible(q):return 'crowd'
    if backend=='planet' and planet_eligible(q):return 'planet'
    if backend=='interior' and interior_eligible(q):return 'interior'
    if backend=='grounded' and outdoor_eligible(q) and adult(q):return 'grounded'
    if backend=='procedural' and outdoor_eligible(q):return 'procedural'
    if backend=='mixed':
        if dune_eligible(q):return 'dune'
        if city_eligible(q):return 'city'
        if historical_eligible(q):return 'historical'
        if interior_eligible(q):return 'interior'
        if planet_eligible(q):return 'planet'
        if crowd_eligible(q):return 'crowd'
        if outdoor_eligible(q):
            if adult(q):return 'grounded'
            if q.get('actor_profile') is None:return 'procedural'
    raise ValueError('Unsupported lab shot: '+str(q.get('scene'))+'/'+str(q.get('location')))

def route_world_key(q):
    if q.get('medaka_route') is not None:return ('medaka',q.get('layout'),q.get('medaka_group'),q.get('medaka_route'))
    if q.get('volcano_route') is not None:return ('volcano',q.get('layout'),q.get('volcano_group'),q.get('volcano_route'))
    if q.get('tropical_version'):return ('tropical_valley',q.get('layout'),q.get('tropical_version'))
    if q.get('rbc_route') is not None:return ('rbc',q.get('layout'),q.get('rbc_group'),q.get('rbc_route'))
    if q.get('alpine_version'):return ('alpine_snow',q.get('layout'),q.get('alpine_version'))
    if q.get('rain_route') is not None:return ('rain_path',q.get('layout'),q.get('rain_group'),q.get('rain_route'))
    if q.get('autumn_route') is not None:return ('autumn',q.get('layout'),q.get('autumn_group'),q.get('autumn_route'))
    if q.get('library_version'):return ('historical_library',q.get('layout'),q.get('library_version'))
    if q.get('fort_version'):return ('historical_fort',q.get('layout'),q.get('fort_version'))
    if q.get('windmill_route') is not None:return ('windmill',q.get('layout'),q.get('windmill_group'),q.get('windmill_route'))
    if q.get('schwarzschild_route') is not None:return ('schwarzschild',q.get('layout'),q.get('blackhole_group'),q.get('blackhole_style'))
    if q.get('rocketbox_version') is not None:return rocketbox_world_key(q)
    if q.get('market_cloth_route') is not None:return ('market_cloth',q.get('layout'),q.get('market_cloth_group'),tuple(q.get('market_cloth_roles') or ()))
    if q.get('city_bus') is not None:return ('city_bus',q.get('layout'),q.get('bus_group'),q.get('city_bus'))
    if q.get('civilian_ferry') is not None:return ('civilian_ferry',q.get('layout'),q.get('ferry_group'),q.get('civilian_ferry'))
    if q.get('sailing_yacht') is not None:return ('sailing_yacht',q.get('layout'),q.get('yacht_group'),q.get('sailing_yacht'))
    if q.get('orbital_visual') is not None:return ('orbital_visual',q.get('layout'),q.get('orbital_group'),q.get('orbital_visual'))
    if q.get('bicycle_route') is not None:return ('bicycle',q.get('layout'),q.get('bicycle_group'),q.get('bicycle_route'))
    if q.get('carriage_route') is not None:return ('horse_cart',q.get('layout'),q.get('carriage_group'),q.get('carriage_route'))
    if q.get('articulated_truck_route') is not None:return ('articulated_truck',q.get('layout'),q.get('articulated_truck_group'),q.get('articulated_truck_route'))
    if q.get('civilian_aircraft') is not None:return ('civilian_aircraft',q.get('layout'),q.get('aircraft_group'),q.get('civilian_aircraft'))
    if q.get('steam_rail') is not None:return ('steam_rail',q.get('layout'),q.get('rail_group'),q.get('steam_rail'))
    if q.get('waterfall_route') is not None:return ('waterfall',q.get('layout'),q.get('waterfall_group'),q.get('waterfall_route'))
    if q.get('ocean_route') is not None:return ('ocean',q.get('layout'),q.get('ocean_group'),q.get('ocean_route'))
    if q.get('road_vehicle') is not None:return ('road_vehicle',q.get('layout'),q.get('road_vehicle_group'),q.get('road_vehicle'),q.get('road_vehicle_mode'))
    if q.get('stationary_track') is not None:return ('stationary',q.get('stationary_group'),q.get('stationary_version'),q.get('ground_cover'),q.get('camera_version'),q.get('layout'),(q.get('actor_profile') or {}).get('id'))
    return (q.get('layout'),q.get('location'),q.get('light'),(q.get('actor_profile') or {}).get('id'),q.get('scene')=='walk' and not q.get('parked'),q.get('space_preset'),q.get('crowd_count',0),*([q['distant_relief']] if q.get('distant_relief') else []),*([q['distant_stands']] if q.get('distant_stands') else []),*([q['scenic_forest']] if q.get('scenic_forest') else []),*([q['scenic_mist']] if q.get('scenic_mist') else []),*([q['far_fir']] if q.get('far_fir') else []),*([q['woodland_dressing']] if q.get('woodland_dressing') else []),*([q['woodland_daylight']] if q.get('woodland_daylight') else []))
def crowd_world_id(q):
    if not crowd_eligible(q):raise ValueError('Unsupported crowd world')
    return '-'.join(map(str,(q['layout'],q['location'],q['light'],q['crowd_count'],(q.get('actor_profile') or {}).get('id','none'))))
def validate_plan_routes(plan,backend):
    try:from .story_context import validate_context_bindings
    except ImportError:from story_context import validate_context_bindings
    validate_context_bindings(plan)
    routes=[resolve_route(q,backend) for q in plan]
    if 'bicycle' in routes and (set(routes)!={'bicycle'} or len({route_world_key(q)for q in plan})!=1):raise ValueError('The pinned illustrative cyclist is standalone only, not a reusable story cast')
    if 'horse_cart' in routes and (set(routes)!={'horse_cart'} or len({route_world_key(q)for q in plan})!=1):raise ValueError('The pinned illustrative horse cart is standalone only, not a reusable story cast')
    if 'articulated_truck' in routes and (set(routes)!={'articulated_truck'} or len({route_world_key(q)for q in plan})!=1):raise ValueError('The pinned illustrative articulated truck is standalone only, not a reusable story cast')
    validate_story_identity(plan)
    rocketbox_groups={}
    for q,r in zip(plan,routes):
        if r in ('rocketbox','rocketbox_walk','rocketbox_seat','rocketbox_sit','rocketbox_pickup'):rocketbox_groups.setdefault(route_world_key(q),[]).append(q)
    for shots in rocketbox_groups.values():
        verify_bridge_group(shots)
        verify_walk_alias_group(shots)
        start=shots[0]['rocketbox_group']
        for q in shots:
            if q['start']!=start:raise ValueError('Discontinuous Rocketbox story clip')
            start+=q['frames']
        if start>shots[0]['rocketbox_group']+shots[0]['rocketbox_frames']:raise ValueError('Excess gesture clock')
    action_groups={}
    for q,r in zip(plan,routes):
        if r=='stationary':action_groups.setdefault(route_world_key(q),[]).append(q)
    for shots in action_groups.values():
        if len(shots)!=3:raise ValueError('Stationary route must preserve three continuous action beats')
        a,b,c=shots;n=sum(q['frames'] for q in shots)
        expected=[{'frame':20,'action':'crouch','amount':.82},{'frame':a['frames']+10,'action':'stand'},{'frame':a['frames']+b['frames']+10,'action':'jump','height':.28}]
        if (not 60<=n<=240 or a['frames']<40 or b['frames']<24 or c['frames']<55 or a['stationary_group']!=a['start'] or b['start']!=a['start']+a['frames'] or c['start']!=b['start']+b['frames'] or any(q.get('stationary_track')!=expected or q.get('stationary_frames')!=n or q.get('actor_profile')!=a.get('actor_profile') for q in shots)):raise ValueError('Incomplete or divergent stationary track')
    totals={}
    for q,r in zip(plan,routes):
        if q.get('gait_track'):
            track=q['gait_track']
            if not isinstance(track,list) or not track or track[0].get('start')!=0 or not any(t.get('gait')=='run' for t in track) or any(not isinstance(t.get('start'),int) or not isinstance(t.get('end'),int) or t['end']<=t['start'] or t.get('gait') not in ('walk','run') or (i and t['start']!=track[i-1]['end']) for i,t in enumerate(track)) or track[-1]['end']>240:raise ValueError('Invalid immutable gait track')
        if r in ('crowd','city','dune','historical','road_vehicle','ocean','waterfall','steam_rail','civilian_aircraft','city_bus','civilian_ferry','sailing_yacht','orbital_visual','bicycle','horse_cart','articulated_truck','market_cloth','schwarzschild','windmill','historical_fort','historical_library','autumn','rain_path','alpine_snow','tropical_valley','rbc','volcano','medaka'):
            k=(r,crowd_world_id(q) if r=='crowd' else route_world_key(q));totals[k]=totals.get(k,0)+q['frames']
            limit={'crowd':150,'city':120,'dune':180,'historical':120,'road_vehicle':151,'ocean':151,'waterfall':151,'steam_rail':151,'civilian_aircraft':151,'city_bus':151,'civilian_ferry':151,'sailing_yacht':151,'orbital_visual':151,'bicycle':151,'horse_cart':151,'articulated_truck':151,'market_cloth':120,'schwarzschild':180,'windmill':151,'historical_fort':151,'historical_library':151,'autumn':181,'rain_path':181,'alpine_snow':151,'tropical_valley':151,'rbc':181,'volcano':181,'medaka':181}[r]
            if totals[k]>limit:raise ValueError(f'{r} route supports at most {limit} continuous world frames')
    groups={}
    for q,r in zip(plan,routes):
        if r=='grounded' and q.get('scene')=='walk' and not q.get('parked'):
            groups.setdefault(route_world_key(q),[]).append(q)
    for shots in groups.values():
        if not any(q.get('gait')=='run' for q in shots):
            if any(q.get('gait_track') for q in shots):raise ValueError('Unrequested gait track')
            continue
        expected=[];start=0
        for q in shots:
            end=start+q['frames'];expected.append({'start':start,'end':end,'gait':q.get('gait','walk')});start=end
        if len({bool(q.get('moss_forest')) for q in shots})!=1:raise ValueError('Moss material changed inside gait world')
        if start>240 or any(q.get('gait_track')!=expected for q in shots):raise ValueError('Incomplete or divergent gait track')
    return routes
