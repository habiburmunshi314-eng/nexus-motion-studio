"""Local-only automatic selection of a reviewed *continuous* motion recipe.

This is deliberately narrower than a generic script-to-scene generator.
Alternate English/Roman Hinglish captions may request the same physical
actions. We retain the original captions on the original source clock;
native rendering, timing approval, source diversity across stories and
further supported recipes are separate obligations. No user caption is
needed by the fixed synthetic source proof renderer.
"""
from __future__ import annotations
from dataclasses import replace
from hashlib import sha256
import re
import unicodedata
try:
    from . import chair_chain_candidate as chair
    from . import wave_pickup_chain_candidate as carton
    from .chair_chain_recipe_clock import fixed_recipe_inputs
    from .scene_recipe_clock import compile_scene_recipe
except ImportError:
    import chair_chain_candidate as chair
    import wave_pickup_chain_candidate as carton
    from chair_chain_recipe_clock import fixed_recipe_inputs
    from scene_recipe_clock import compile_scene_recipe

VERSION='reviewed-source-caption-binding-v1'
# Two physically reviewed adapters: exact source actor, dry forest, daylight,
# fixed chair present from introduction, ordered actions, no additional actor,
# requested look, object, weather or action. Patterns are not user supplied.
CHAIR_PATTERNS=(
    (r'(?:a|one) chair (?:waits|stands|is standing|is placed) on (?:the|a) dry forest (?:trail|path)',
     r'sookhe jungle ke raaste par ek kursi (?:rakhi|khadi) hai'),
    (r'an adult man (?:walks up|approaches) and stops in (?:the )?daylight',
     r'din ki roshni mein ek aadmi paas aakar rukta hai'),
    (r'he turns (?:to the )?right',r'(?:woh|wo) (?:daayein|dayein|daayen) mudta hai'),
    (r'he turns (?:to the )?right again',r'(?:phir|fir) (?:woh|wo) (?:daayein|dayein|daayen) mudta hai'),
    (r'he waves (?:hello|a hand)',r'(?:woh|wo) haath hilata hai'),
    (r'he sits(?: down)? on the same chair',r'(?:woh|wo) usi kursi par baithta hai'),
)
# A second exact source recipe has a materially different action sequence.
# Generic user captions must expressly establish the dry daylight woodland,
# original fixture/table and carton; the code-owned synthetic proof itself
# is not a general semantic match or a source of user caption text.
CARTON_PATTERNS=(
    (r'in a dry forest in daylight, an adult man waves beside a table with a carton on it',
     r'an adult man waves beside a carton on a table on a dry forest trail in daylight',
     r'din ki roshni mein sookhe jungle mein ek aadmi me[sz] par rakhe carton ke paas haath hilata hai'),
    (r'he shifts his stance',r'he takes two short steps',
     r'(?:woh|wo) (?:apne pairon ki jagah badalta hai|do chhote kadam leta hai)'),
    (r'he lifts the same carton',r'he picks up the same carton(?: with his left hand)?',
     r'(?:woh|wo) usi carton ko (?:(?:baayein|bayein|baayen) haath se )?uthata hai'),
)
def _matches(lines,patterns):
    return len(lines)==len(patterns) and all(any(re.fullmatch(p,_normal(line)) for p in choices)
             for line,choices in zip(lines,patterns))
def _normal(text):
    line=' '.join(unicodedata.normalize('NFKC',text).casefold().split())
    return line[:-1] if line.endswith('.') else line

def _held(reason):
    return {'version':VERSION,'status':'held_no_reviewed_recipe','reason':reason,
            'full_story_verified':False,'live_route_authorized':False}

def propose_reviewed_recipe(raw, *, reserved_assets=(), required_frames=None):
    """Return a private local caption-to-source binding, never live approval.

    A source asset reserved by another script in a batch cannot silently
    recast; without another physically reviewed compatible actor, hold.
    Original source timing is immutable. A production caller must separately
    check actual caption/narration pacing, native proof and export readiness.
    """
    if not isinstance(raw,str) or not raw.strip() or len(raw)>30000:
        raise ValueError('Need bounded plain text script')
    if not isinstance(reserved_assets,(tuple,list,set,frozenset)) or len(reserved_assets)>256 or not all(
            isinstance(a,str) and re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,79}',a) for a in reserved_assets):
        raise ValueError('Invalid independently reserved source actors')
    if required_frames is not None and (type(required_frames) is not int or not 1<=required_frames<=9000):
        raise ValueError('Require bounded original-clock integer frames')
    lines=raw.splitlines()
    if _matches(lines,CHAIR_PATTERNS):
        adapter=chair;inputs_fn=fixed_recipe_inputs
    elif _matches(lines,CARTON_PATTERNS):
        adapter=carton;inputs_fn=carton.typed_recipe_inputs
    else:
        return _held('no_exact_reviewed_action_sequence_and_context')
    if adapter.ASSET in reserved_assets:
        return _held('verified_asset_already_reserved')
    if required_frames is not None and required_frames!=adapter.FULL_FRAMES:
        return _held('requested_duration_differs_from_source_clock')
    # Verify native source closure and fixed plan independently, then bind
    # private local user captions without replacing the reviewed source.
    fixed_plan,fixed_meta=adapter.build_candidate()
    resolved=adapter.resolve_fixed_proof_route(fixed_plan,fixed_meta)
    inputs=inputs_fn()
    inputs['beats']=tuple(replace(b,caption=l) for b,l in zip(inputs['beats'],lines))
    recipe=compile_scene_recipe(**inputs)
    g=fixed_meta['scene_graph_requirements']
    if len(recipe['stages'])!=len(fixed_plan) or len(recipe['stages'])!=len(g['stages']) or any(
           s['start']!=q['start'] or s['frames']!=q['frames'] or
           s['source_clip']!=st['source_clip'] or s['source_first_frame']!=st['source_first_frame']
           for s,q,st in zip(recipe['stages'],fixed_plan,g['stages'])):
        raise ValueError('Source recipe clock differs from reviewed candidate')
    return {'version':VERSION,'status':'reviewed_recipe_match_not_rendered',
            'script_sha256':sha256(raw.encode()).hexdigest(),'frames':recipe['frames'],'fps':recipe['fps'],
            'source':{'asset':adapter.ASSET,'route':resolved['route'],
                      'fixed_plan_id':fixed_meta['plan_id'],
                      'source_manifest_sha256':resolved['source_manifest_sha256'],
                      'scope':'same exact reviewed M01 physical source; alternative local captions only'},
            'caption_map':[{'caption':r['caption'],'caption_sha256':r['original_caption_sha256'],
                            'start':r['start'],'end':r['end'],'frames':r['frames']} for r in recipe['stages']],
            'recipe':recipe,'physical_objects':g['objects'],
            **({'motion_source_contract':g['motion_source_contract']} if 'motion_source_contract' in g else {}),
            'caption_timing_review_required':True,
            'full_story_verified':False,'live_route_authorized':False}
