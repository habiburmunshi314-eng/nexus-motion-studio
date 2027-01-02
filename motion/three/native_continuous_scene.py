"""Join actual reviewed static-world and one-object grasp tracks.

Separate measurements of actor/fixture and object ownership must refer to
the very same absolute original tick, immutable world/actor and support.
In this first reusable combination, fixtures exist from frame zero; any
later physical introduction, release or articulated support needs its own
reviewed adapter. This is necessary, not sufficient, native evidence.
"""
from __future__ import annotations
try:
    from . import native_scene_track as static
    from . import native_grasp_track as grasp
except ImportError:
    import native_scene_track as static
    import native_grasp_track as grasp


def validate_continuous_scene(static_spec, static_rows, grasp_spec, grasp_rows):
    """Check the same fixture and object throughout one physical scene.

    Route adapters independently establish the actual geometry, source
    assets, original animation seams, support/contact/collision measures
    and visibility. Never use a claimed pass flag or this receipt alone
    to authorize live rendering.
    """
    static.validate_spec(static_spec)
    grasp.validate_spec(grasp_spec)
    actor_id = static_spec['actor']['id']
    if (static_spec['worldId'] != grasp_spec['worldId'] or
            static_spec['frames'] != grasp_spec['frames'] or
            actor_id != grasp_spec['actorId']):
        raise ValueError('Need same world, original clock and immutable actor across native tracks')
    support_id = grasp_spec['supportId']
    fixtures = {o['id']: o for o in static_spec['objects']}
    if grasp_spec['objectId'] in fixtures:
        raise ValueError('Movable object must be distinct from every immovable fixture')
    if support_id not in fixtures:
        raise ValueError('Grasp support is not an independently measured persistent fixture')
    if any(o['lifetime'] != [0,static_spec['frames']] for o in fixtures.values()):
        raise ValueError('Persistent fixtures must exist from frame zero in this same-world adapter')
    if grasp_spec['gripId'] not in (actor_id+':left-hand', actor_id+':right-hand'):
        raise ValueError('Grip must belong to the measured actor-qualified hand ID')
    # Recompute both independent validators instead of accepting alleged receipts.
    # They check every source tick, including missing rows, collision counts,
    # stable geometry/hash, fixture support and bounded absolute movement.
    checked_world = static.validate_track(static_spec, static_rows)
    checked_grasp = grasp.validate_grasp_track(grasp_spec, grasp_rows)
    return {'status':'reviewed_native_persistent_support_grasp_checked',
            'worldId':static_spec['worldId'],'actorId':actor_id,
            'frames':static_spec['frames'],'supportId':support_id,
            'objectId':grasp_spec['objectId'],'graspFrame':grasp_spec['graspFrame'],
            'staticTrack':checked_world,'graspTrack':checked_grasp,
            'bindingSha256':static.digest({'staticSpec':checked_world['specSha256'],
                'staticStates':checked_world['statesSha256'],'graspSpec':checked_grasp['specSha256'],
                'graspStates':checked_grasp['statesSha256']}),
            'full_story_verified':False,'live_route_authorized':False,
            'scope':'same-clock static fixtures and single supported grip; source/contact/collision/visibility and narrative require route-specific proof'}
