"""Adapters for two existing, previously verified NEXUS routes.

Install next to planner.py (motion/) and add motion/three to the import path
as plan_lab_job.py already does. Candidate only; legacy implementation stays intact.
"""
from scene_registry import AssetPin, ProofPin, RouteSpec, Registry, digest
from planner import mountain_waterfall, coastal_fishing_boat
from scene_route import waterfall_eligible, coastal_ocean_eligible
from waterfall_contract import verify_meta as waterfall_meta, verify_row as waterfall_frame, render_row as waterfall_render_row, pose as waterfall_pose
from ocean_contract import SHA as BOAT_SHA, verify_meta as ocean_meta, verify_row as ocean_frame, pose as ocean_pose, render_row as ocean_render_row


def _adjacent(a,b):
    if b['frame']!=a['frame']+1:raise ValueError('Frame continuity failed')


def waterfall_setup(meta,q):
    expected='mountain-fall-v1-'+str(q['layout'])+'-'+str(q['waterfall_group'])
    if meta.get('actor') is not None or meta.get('seed')!=q['layout'] or meta.get('world')!=expected:
        raise ValueError('Wrong waterfall world identity')
    sig=waterfall_meta(meta)
    return digest([expected,sig])


def waterfall_check(row,frame,meta):
    waterfall_frame(row,frame,meta['fallH'])
    return row['pose']


def ocean_setup(meta,q):
    expected='coastal-fishing-v1-'+str(q['layout'])+'-'+str(q['ocean_group'])
    if meta.get('actor') is not None or meta.get('world')!=expected:
        raise ValueError('Wrong ocean world identity')
    ocean_meta(meta)
    return digest([expected,meta['boatSha'],meta['wave_count'],meta['significantHeight'],meta['vertices']])


def ocean_check(row,frame,meta):
    ocean_frame(row,frame)
    # Stronger than merely checking a hex-shaped reported pose: recompute.
    physical={'frame':frame,'z':row['z'],'bodyY':row['heave'],'target':sum(row['support'])/4,'heaveError':row['heaveError'],'normal':row['normal'],'support':row['support']}
    if ocean_pose(physical)!=row['pose']:raise ValueError('Ocean pose digest mismatch')
    return row['pose']


ROCK_SOURCE='https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rock_3/'
TEVY_SOURCE='https://tevy.dev/models/'
WATERFALL_PINS=(
    AssetPin('rock-diff','2e7d3905a272ac7a83b0011e8d453909a6a69bb020bfa99ea1e203c9f7d549df','CC0-1.0',ROCK_SOURCE+'rock_3_diff_2k.jpg'),
    AssetPin('rock-normal','018b06ff3c50f5bfca8619bd6807d20a35186fea8e02b18e85d0564932beade6','CC0-1.0',ROCK_SOURCE+'rock_3_nor_gl_2k.jpg'),
    AssetPin('rock-rough','6e99d48bd19758e3bc7d008165fa14804da6c7a2a5f654f42a5b277198873c3a','CC0-1.0',ROCK_SOURCE+'rock_3_rough_2k.jpg'),
    AssetPin('pine-lod1','9b6b04bd8c42f94abb5f6553106642eec808439ae2309846583b915c9b1c8d90','CC0-1.0',TEVY_SOURCE+'scots-pine/v1/lod1.glb'),
    AssetPin('pine-lod2','56a64a57948d13d22ed859bcee0ce5e284159a069942d2ea0e3f0d2169a41a8b','CC0-1.0',TEVY_SOURCE+'scots-pine/v1/lod2.glb'),
    AssetPin('beech-lod1','20be1b2801f72cebeb3d5b91a5b275e7645de54d160771e881ea9061b8e726c3','CC0-1.0',TEVY_SOURCE+'european-beech/v1/lod1.glb'),
    AssetPin('beech-lod2','f52e44fc1de7bcd31c1eb6a2cdcd509e5fae18d7ab2162f89d1bdbe17eac5f00','CC0-1.0',TEVY_SOURCE+'european-beech/v1/lod2.glb'),
)
OCEAN_PINS=(AssetPin('fishing-boat',BOAT_SHA,'CC0-1.0','https://mint.gg/free-3d-models/download/small-fishing-boat.glb'),)
WATERFALL_PROOF=ProofPin('578c8c18ce79b74f399f4dfc67897e5b7b09562eb6472c88b71e7aff02b4152a','f16a637daf3b6b6e631d65f6f6654934b5e6c6873e53b5e19880156016efe24a',10)
OCEAN_PROOF=ProofPin('7d64cd70361ae9aba8c7276a7443aeaa52f0150532f46cbbd01dfe565064a906','80073cb9a279903bb6521ecb8fbd61fa2aa86d169f4ade9e344525520131d269',10)

WATERFALL=RouteSpec('waterfall','mountain-fall-v1','waterfall','waterfall','mountain','waterfall_route','waterfall_group',151,24,'waterfall_scene.html',('prepare_waterfall.py','prepare_tevy_trees.py'),WATERFALL_PINS,WATERFALL_PROOF,mountain_waterfall,waterfall_eligible,waterfall_setup,waterfall_check,_adjacent,waterfall_render_row,'previousWaterfallState',lambda raw,meta:waterfall_pose(raw,meta['fallH']))
OCEAN=RouteSpec('ocean','fishing-boat-v1','fishing_boat','ship','sea','ocean_route','ocean_group',151,45,'ocean_scene.html',('prepare_ocean.py',),OCEAN_PINS,OCEAN_PROOF,coastal_fishing_boat,coastal_ocean_eligible,ocean_setup,ocean_check,_adjacent,ocean_render_row,'previousOceanState',lambda raw,meta:ocean_pose(raw))
REGISTRY=Registry((WATERFALL,OCEAN))
