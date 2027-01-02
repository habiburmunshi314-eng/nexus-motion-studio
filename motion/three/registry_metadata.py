"""Read-only examples of fourteen existing route contracts/overlay capabilities.

Catalog metadata is not the runtime selector. This does not register new
routes, infer flags from narration, execute hooks, or supply synthetic proof
pins. Existing planner, renderer and shard guards remain authoritative.
Manifest hashes bind this metadata to the inspected local source provenance.
"""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re
from types import MappingProxyType
from .scene_registry import digest

ROOT = Path(__file__).resolve().parent

@dataclass(frozen=True)
class RouteMetadata:
    name: str
    version: str
    flag: str
    group: str | None
    render_route: str
    page: str
    prepare: tuple[str,...]
    shard_frames: int
    frame_bound: int | None
    provenance: tuple[tuple[str,str],...]
    guard: str
    setup: str
    row: str | None
    previous: str | None
    auto_select: bool = False

    def __post_init__(self):
        names=(self.name,self.version,self.flag,self.render_route)
        if not all(re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*',x) for x in names):
            raise ValueError('Invalid metadata identifier')
        if self.group is not None and not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*',self.group):
            raise ValueError('Invalid route group')
        if self.flag==self.group or self.auto_select is not False:
            raise ValueError('Metadata-only, no automatic selector authorization')
        if not re.fullmatch(r'[A-Za-z0-9_-]+\.html', self.page):
            raise ValueError('Static local page only')
        if not self.prepare or not all(re.fullmatch(r'prepare_[A-Za-z0-9_-]+\.py',x) for x in self.prepare):
            raise ValueError('Static local preparation metadata only')
        if type(self.shard_frames) is not int or not 1<=self.shard_frames<=900:
            raise ValueError('Invalid shard size')
        if self.frame_bound is not None and (type(self.frame_bound) is not int or not self.shard_frames<=self.frame_bound<=900):
            raise ValueError('Invalid example frame bound')
        if not self.provenance or not all(re.fullmatch(r'[A-Za-z0-9_-]+\.(?:md|json)',f) and re.fullmatch(r'[0-9a-f]{64}',h) for f,h in self.provenance):
            raise ValueError('Exact local provenance manifest pins required')

    @property
    def kind(self):
        return 'overlay' if self.render_route=='procedural' else 'primary'

    @property
    def source_snapshot_digest(self):
        # Identifies the inspected provenance records, NOT runtime render proof.
        return digest([self.name,self.version,self.provenance])

    def verify_provenance(self):
        for filename,expected in self.provenance:
            if sha256((ROOT/filename).read_bytes()).hexdigest()!=expected:
                raise ValueError('Changed source provenance: '+filename)
        return self.source_snapshot_digest

METADATA = MappingProxyType({r.name:r for r in (
    RouteMetadata('steam_rail','mountain-steam-v1','steam_rail','rail_group','steam_rail','steam_rail_scene.html',
        ('prepare_quality.py','prepare_rail.py','prepare_tevy_trees.py'),12,151,
        (('rail_provenance.json','49d06621ff772b6d4e705a92c322f743a0e6d99b9d1174e5f5b638365a96c5ab'),),
        'scene_route.steam_rail_eligible','rail_contract.verify_meta','rail_contract.rail_frame_row','previousRailState'),
    RouteMetadata('civilian_aircraft','regional-turboprop-v1','civilian_aircraft','aircraft_group','civilian_aircraft','turboprop_scene.html',
        ('prepare_quality.py','prepare_turboprop.py'),15,151,
        (('turboprop_provenance.json','07c82e73dd2176ee22b4f04ae42bd3600bd9a0271541a57887e9f874c9a5842a'),),
        'scene_route.civilian_aircraft_eligible','turboprop_contract.verify_meta','turboprop_contract.render_row','previousAircraftState'),
    RouteMetadata('market_cloth','historical-market-cloth-v1','market_cloth_route','market_cloth_group','market_cloth','market_cloth_scene.html',
        ('prepare_quality.py','prepare_tevy_trees.py','prepare_roamwright_town.py'),12,120,
        (('market_cloth_provenance.md','86044982b57157a099f13716f4cfa83098f919c2ffd6a389ec01506b373a09fe'),('roamwright_town_pins.json','342a6c1883cd47b01eafe013f875f237bc075abc1b8a3346838bdcea4515e842')),
        'market_cloth_selector.market_eligible','market_cloth_contract.verify_meta','market_cloth_contract.render_row','marketPose'),
    RouteMetadata('scenic_mist','valley-density-v1','scenic_mist',None,'procedural','quality.html',
        ('prepare_quality.py','prepare_tevy_trees.py'),60,900,
        (('scenic_mist_provenance.md','0c04f91b0818e621512475c38ae3eefbd1d0fdb392c52e8dc0efe7b1350506b6'),),
        'scenic_mist_contract.validate_scenic_mist','scenic_mist_contract.verify_scenic_mist',None,None),
    RouteMetadata('far_fir','yomotsu-lod2-v1','far_fir',None,'procedural','quality.html',
        ('prepare_quality.py','prepare_tevy_trees.py'),60,900,
        (('far_fir_provenance.md','05af7c5492039e8dcbaa2e7244e615ae7d5cffc49f7765252ce3bdc895cc880a'),),
        'far_fir_contract.validate_far_fir','far_fir_contract.verify_far_fir',None,None),
    RouteMetadata('rocketbox','rocketbox-stationary-v1','rocketbox_version','rocketbox_group','rocketbox','rocketbox_route.html',
        ('prepare_quality.py','prepare_rocketbox.py'),12,181,
        (('rocketbox_pins.json','328457c9bfbe4199fa2bb58f097c493a45046442c2d34c3de865b08bc02e4642'),
        ('rocketbox_environment_pins.json','b46dafd9b4be0b90bd84bb3478746c7370e174b81b2a9409bb07116c897fec94'),
        ('rocketbox_prop_provenance.json','a933b712ba2bf93271b791a2e7879d310e56b90417d147b78bc51f4e97e546e3'),
        ('rocketbox_door_provenance.json','7c269799e00b37e2d694326d1ec7d1957c0de407f4146e4d6e0891c029aa2cb6'),
        ('rocketbox_phone_provenance.json','ea8f48b83bbe2721e2a465f18290f9429c152ca583847f6c2bdf220ed093291d'),
        ('rocketbox_device_provenance.json','93321515c61114a82d9e9959ae6ce9e2ece323536cb23cd859ed580edb0f6f23')),
        'rocketbox_contract.eligible','rocketbox_contract.validate_meta','rocketbox_contract.validate_row','previousRocketboxPose'),
    RouteMetadata('rocketbox_walk','rocketbox-walk-v1','rocketbox_version','rocketbox_group','rocketbox_walk','rocketbox_walk.html',
        ('prepare_quality.py','prepare_rocketbox.py'),12,181,
        (('rocketbox_pins.json','328457c9bfbe4199fa2bb58f097c493a45046442c2d34c3de865b08bc02e4642'),
        ('rocketbox_environment_pins.json','b46dafd9b4be0b90bd84bb3478746c7370e174b81b2a9409bb07116c897fec94'),
        ('rocketbox_walk_provenance.json','d1e19fb30dd16be69d7d76bc40b2177c3a005baaf351583eb3930fa43072a830'),
        ('rocketbox_bridge_provenance.json','b3c72c7fed9c8434027223d2d2e5a50e32cde00c8d4506688650656ab666f82c')),
        'rocketbox_walk_contract.eligible_walk','rocketbox_walk_contract.verify_walk_meta','rocketbox_walk_contract.verify_walk_row','advanceRocketboxWalk'),
    RouteMetadata('rocketbox_seat','rocketbox-seat-v1','rocketbox_version','rocketbox_group','rocketbox_seat','rocketbox_seat.html',
        ('prepare_quality.py','prepare_rocketbox.py'),12,120,
        (('rocketbox_pins.json','328457c9bfbe4199fa2bb58f097c493a45046442c2d34c3de865b08bc02e4642'),
        ('rocketbox_environment_pins.json','b46dafd9b4be0b90bd84bb3478746c7370e174b81b2a9409bb07116c897fec94'),
        ('rocketbox_seat_provenance.json','66df635f7a991b8b84d54518e38d55850162023755ed6fefd81f2d6cf177df17')),
        'rocketbox_seat_contract.eligible_seat','rocketbox_seat_contract.verify_meta','rocketbox_seat_contract.verify_row','advanceRocketboxSeat'),
    RouteMetadata('rocketbox_sit','rocketbox-sit-idle-v1','rocketbox_version','rocketbox_group','rocketbox_sit','rocketbox_sit.html',
        ('prepare_quality.py','prepare_rocketbox.py'),12,118,
        (('rocketbox_pins.json','328457c9bfbe4199fa2bb58f097c493a45046442c2d34c3de865b08bc02e4642'),
        ('rocketbox_environment_pins.json','b46dafd9b4be0b90bd84bb3478746c7370e174b81b2a9409bb07116c897fec94'),
        ('rocketbox_sit_provenance.json','906c13906fdb175af17de799bc8ea5329470ee79d3315539a10e43856023daad')),
        'rocketbox_sit_contract.eligible_sit','rocketbox_sit_contract.verify_meta','rocketbox_sit_contract.verify_row','advanceRocketboxSit'),
    RouteMetadata('rocketbox_pickup','rocketbox-pickup-v1','rocketbox_version','rocketbox_group','rocketbox_pickup','rocketbox_pickup.html',
        ('prepare_quality.py','prepare_rocketbox.py'),12,37,
        (('rocketbox_pins.json','328457c9bfbe4199fa2bb58f097c493a45046442c2d34c3de865b08bc02e4642'),
        ('rocketbox_environment_pins.json','b46dafd9b4be0b90bd84bb3478746c7370e174b81b2a9409bb07116c897fec94'),
        ('rocketbox_pickup_pins.json','35f323e53a07df13e8ccb1f52fceee1d612725bcddf1ea313c6a06bd74ffe8d4'),
        ('rocketbox_pickup_provenance.json','a96ee5b350e8e042c73df898ab752cc1ddee1828b92dcb4fe54a493b80386d1b')),
        'rocketbox_pickup_contract.eligible_pickup','rocketbox_pickup_contract.verify_meta','rocketbox_pickup_contract.verify_row','advanceRocketboxPickup'),
    RouteMetadata('city_bus','non-step-city-bus-v1','city_bus','bus_group','city_bus','city_bus_scene.html',
        ('prepare_quality.py','prepare_city_bus.py'),15,151,
        (('city_bus_pins.json','85f5e2f2a925e7690fdd799ad020bbb4f1c85a6cef361f47658be3d6e896d44c'),),
        'scene_route.city_bus_eligible','city_bus_contract.verify_meta','city_bus_contract.render_row','previousCityBusState'),
    RouteMetadata('schwarzschild','schwarzschild-disk-v1','schwarzschild_route','blackhole_group','schwarzschild','schwarzschild_scene.html',
        ('prepare_quality.py',),24,180,
        (('schwarzschild_provenance.md','ac49df3b7f29ad494ce3a2edd3a2383071e0dd83dfe3818eb5d35a4f8e4bbf0c'),),
        'scene_route.schwarzschild_eligible','schwarzschild_contract.verify_meta','schwarzschild_contract.render_row','previousBlackholeState'),
    RouteMetadata('civilian_ferry','car-ferry-v1','civilian_ferry','ferry_group','civilian_ferry','ferry_lab_scene.html',
        ('prepare_quality.py','prepare_ferry.py'),15,151,
        (('ferry_pin.json','43a504c69d53b8dc9e0ad1137cf3259367d2d4d8eb9e8d0157c8a8eceb38f552'),),
        'scene_route.civilian_ferry_eligible','ferry_route_contract.verify_meta','ferry_route_contract.render_row','previousFerryState'),
    RouteMetadata('windmill','mountain-historic-windmill-v1','windmill_route','windmill_group','windmill','windmill_scene.html',
        ('prepare_quality.py','prepare_windmill.py','prepare_tevy_trees.py'),12,151,
        (('windmill_pins.json','8ef3bcda475df342e6ace1a30e859c6914541f514c5dab952859e8a30e598c68'),
         ('windmill_provenance.md','067eb8da5ff8b3fc654529ff1a188f7122fc05dac3ceb4c83809fbbaf9458de9')),
        'windmill_selector.windmill_eligible','windmill_contract.verify_meta','windmill_contract.render_row','windmillPose'),
    RouteMetadata('historical_fort','modular-fort-courtyard-v1','fort_version',None,'historical_fort','fort_native.html',
        ('prepare_quality.py','prepare_fort.py'),12,151,
        (('fort_pins.json','f35b5f7d5c7c5b1534ffde41e341c6c39f1e3b3b5ab3c3fed4829b143ed55247'),
         ('fort_provenance.md','82a1cc497181d4e586e99c81aa3cb2a87cc7d2c0082a0a4ec5dc8e8320d86a17')),
        'fort_contract.eligible','fort_contract.verify_fort','fort_contract.verify_frame',None),
    RouteMetadata('horse_cart','generic-wooden-horse-cart-v1','carriage_route','carriage_group','horse_cart','carriage_lab_scene.html',
        ('prepare_quality.py','prepare_carriage.py','prepare_tevy_trees.py'),12,151,
        (('carriage_pins.json', 'b6988a36dc22f616541bae6db0cff45ed06bf49b2965fa16f449b37e5c52f5c2'),
         ('carriage_wood_pins.json', '13de74a09b1425b7610832142bd908f2954cbdda23f1f3558dc4fa8f7a8a9e50'),
         ('carriage_provenance.md', 'd25988f61cedf5f3667ca75b18be0499fb50d8d202bd0f50e5ca8b2935bba5bf'),
         ('carriage_gait.json', 'cd44d2b506a7d02b982f090505787b4c727b9b55ec27ec384ecfa73b2614a961'),
         ('carriage_hoof_samples.json', '9c6da26596ca9133a8fc968b4d93e085d329beabcef55690f228d804d0a09021'),
         ('carriage_harness.json', '504086cf487560c7b9e627d981c3e41f70c7b7ed50b9c3de5aa5563899b409f5'),
         ('carriage_removed_stand.json', '75f7efe131961fd197b7e87488fd9dfd8841161e992c53cf9fc125d9c678b9fd'),
         ('carriage_wood_faces.json', 'a5884beeef75f9629cf5aabb16036b8bd146692045af90ed9eba725ebdb4c5d5'),
         ('tevy_tree_pins.json', '9efe74b541dc68232b029e750013d83c7160960683712d536103670c41c89525')),
        'scene_route.horse_cart_eligible','carriage_contract.verify_meta','carriage_contract.render_row','previousCarriageState'),
    RouteMetadata('medaka','medaka-freshwater-stream-v1','medaka_route','medaka_group','medaka','medaka_native.html',
        ('prepare_quality.py','prepare_medaka.py'),12,181,
        (('medaka_pins.json','1d68a4e21486dc8a9a55a2b738bc4b3c60ffef1ef9b347de60d19c9fde37340a'),('medaka_provenance.md','ac66d7d20ad4d9c3bbb916ab410734abdd016f1eb25537bcb2709ad488f813ff')),
        'medaka_selector.eligible','medaka_contract.verify_meta','medaka_contract.render_row','medakaPose'),
    RouteMetadata('volcano','fictional-volcanic-mountain-dusk-v1','volcano_route','volcano_group','volcano','volcano_native.html',
        ('prepare_quality.py',),12,181,
        (('volcano_texture_pins.json','7c500563bfbe46439ef8db25f517c0d9cb3d8470c08d93cd215d6a6d1b51aa24'),('volcano_provenance.md','9b3e914c40c1783ed67640effaf14ca9f3b72584f44579cea12af8efc8fdeaa6')),
        'volcano_selector.eligible','volcano_contract.verify_meta','volcano_contract.render_row','volcanoPose'),
    RouteMetadata('historical_library','fictional-historic-library-v1','library_version',None,'historical_library','historic_library_native.html',
        ('prepare_quality.py','prepare_historic_library.py'),12,151,
        (('historic_library_pins.json','6ae2f024d4a8426f75407fbaefdb7afe4f7521f6c1d239f3a704c805cb000233'),
         ('fort_pins.json','f35b5f7d5c7c5b1534ffde41e341c6c39f1e3b3b5ab3c3fed4829b143ed55247'),
         ('historic_library_provenance.json','4446b44f3098e8274bcf4adf2e89652100492a0bbccc6c2e024bec8803885aed')),
        'historic_library_contract.eligible','historic_library_contract.verify_library','historic_library_contract.verify_frame',None),
)})

# Other existing primary capabilities that cannot coexist with a registered
# primary or scenic overlay. Never mutate the original plan.
OTHER_PRIMARY=('waterfall_route','waterfall_group','ocean_route','ocean_group',
               'road_vehicle','road_vehicle_group','road_vehicle_mode','stationary_track','stationary_group','autumn_route','autumn_group')
# A flag family can have multiple verified versions (stationary, walk, already-seated and male sit transition).
# Select only one already-tagged version; never infer it from auxiliary data.
AUXILIARY={'rocketbox_version':('rocketbox_clip','rocketbox_asset','rocketbox_prop','rocketbox_source_start','bridge_version','bridge_clause'),
           'market_cloth_route':('market_cloth_roles',),
           'schwarzschild_route':('blackhole_style',),
           'fort_version':('fort_fictional','fort_alias',),'library_version':('library_fictional',)}


def describe_existing(q, backend='mixed', *, resolve_route):
    """Read metadata of an already-tagged shot after applying its live guard.

    Inject the existing resolver function from audited app code; no string
    dispatch or imports from input. This helper does not change rendering.
    """
    families={}
    for r in METADATA.values():families.setdefault((r.flag,r.group),[]).append(r)
    entries=[]
    for (flag,group),variants in families.items():
        claimed=q.get(flag) is not None or (group and q.get(group) is not None) or any(q.get(k) is not None for k in AUXILIARY.get(flag,()))
        if not claimed:continue
        matches=[r for r in variants if q.get(flag)==r.version]
        if len(matches)!=1:raise ValueError('Incomplete or unsupported existing capability version')
        entries.extend(matches)
    entries=tuple(entries)
    if not entries:return tuple()
    primary=[r for r in entries if r.kind=='primary']
    overlay=[r for r in entries if r.kind=='overlay']
    if len(primary)>1 or (primary and overlay) or len(overlay)>1 or any(q.get(k) is not None for k in OTHER_PRIMARY):
        raise ValueError('Conflicting existing capability metadata')
    for r in entries:
        if q.get(r.flag)!=r.version or (r.group and (type(q.get(r.group)) is not int or q[r.group]<0)):
            raise ValueError('Incomplete or invalid capability version/group')
        if resolve_route(q,backend)!=r.render_route:
            raise ValueError('Existing route guard does not admit capability')
    return entries
