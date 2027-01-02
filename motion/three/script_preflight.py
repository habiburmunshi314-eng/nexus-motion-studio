"""Read-only planning diagnostics: no render, downloads, or script publication.

Use the exact current NEXUS lab planner (full duration, not smoke caps).
A successful plan is a routing/continuity check, not evidence that a video
has been rendered or that the visual quality is acceptable.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from plan_lab_job import build

MAX_DIAGNOSTICS = 32

def _summary(shots, tasks, meta):
    counts = Counter()
    frames_by_route = Counter()
    actors = {}
    for q, route in zip(shots, meta['routes']):
        counts[route] += 1
        frames_by_route[route] += q['frames']
        profile = q.get('actor_profile')
        if profile:
            entry = actors.setdefault(profile['id'], {'shots': 0, 'source_assets': set()})
            entry['shots'] += 1
            if q.get('rocketbox_asset'):
                entry['source_assets'].add(q['rocketbox_asset'])
    return {
        'status': 'plan_valid_not_rendered',
        'plan_id': meta['plan_id'],
        'fps': 30,
        'frames': meta['frames'],
        'shots': len(shots),
        'shards': len(tasks),
        'largest_shard_frames': max(t['end'] - t['start'] for t in tasks),
        'routes': {r: {'shots': counts[r], 'frames': frames_by_route[r]} for r in sorted(counts)},
        'actors': {a: {'shots': v['shots'], 'source_assets': sorted(v['source_assets'])}
                   for a, v in sorted(actors.items())},
        'generic_routes': sorted(r for r in counts if r in ('procedural', 'grounded', 'crowd')),
        'quality_unknown': True,
    }

def preflight(raw, *, textured_lead=False, textured_forest=False, semantic_synonyms=False, strict_subject_coverage=False, semantic_route_hints=False, semantic_context=False, reviewed_recipe=False):
    if type(reviewed_recipe) is not bool:raise ValueError('Invalid reviewed recipe mode')
    if type(strict_subject_coverage) is not bool:raise ValueError('Invalid strict subject coverage mode')
    if type(semantic_route_hints) is not bool:raise ValueError('Invalid semantic route hints mode')
    def complete(report):
        if reviewed_recipe and isinstance(raw,str) and raw.strip() and len(raw)<=30000:
            from three.reviewed_scene_recipe_binding import propose_reviewed_recipe
            # Private local diagnostics only. Keep generic routing and its hold
            # unchanged; never rewrite or publish the caller's text.
            report['reviewed_recipe']=propose_reviewed_recipe(raw)
        if semantic_route_hints:
            from three.semantic_route_hints import hint_manifest
            report['route_hints']=hint_manifest(raw,textured_lead=textured_lead,textured_forest=textured_forest)
        return report
    if type(semantic_context) is not bool:raise ValueError('Invalid semantic context mode')
    flags = dict(textured_lead=textured_lead, textured_forest=textured_forest, semantic_synonyms=semantic_synonyms, semantic_context=semantic_context)
    try:
        shots,tasks,meta=build(raw, **flags)
        report=_summary(shots,tasks,meta)
        if semantic_context:
            bindings={}
            for q in shots:
                if q.get('context_binding') is not None:
                    bindings.setdefault(q['rocketbox_group'],{**q['context_binding'],
                        'group':q['rocketbox_group'],'actor':q['actor_profile']['id'],
                        'source_asset':q['rocketbox_asset'],'layout':q['layout']})
            report['semantic_context']={'status':'bound_full_plan_not_rendered','bindings':list(bindings.values()),
                                        'caption_rewritten':False,'continuous_pose_transition_proven':False}
            # Exact identity binding is not a continuous physical sequence.
            # Existing native actions initialize independent authored worlds.
            # Until a persistent scene-state ledger and actual transitions are
            # verified, do not present such a story as ready for full render.
            if bindings:
                reasons=[]
                prior_by_group={q.get('rocketbox_group'):q for q in shots if q.get('rocketbox_group') is not None}
                for group,b in sorted(bindings.items()):
                    prev=prior_by_group[b['previous_group']]
                    reasons.append({'group':group,'previous_group':b['previous_group'],
                                    'reason':'unverified_actor_root_and_pose_transition',
                                    'previous_clip':prev.get('rocketbox_clip'),'next_clip':b['clip']})
                    if b['clip']=='sit_idle':
                        reasons.append({'group':group,'previous_group':b['previous_group'],
                                        'reason':'unverified_persistent_chair_anchor_and_approach'})
                report['scene_continuity']={'status':'visual_review_held','persistent_world_proven':False,
                    'object_lifetimes_proven':False,'transition_physics_proven':False,
                    'requirements':reasons,'scope':'same-world actor context; no full story render approval'}
                report['plan_status']=report['status'];report['status']='visual_review_held'
            else:
                report['scene_continuity']={'status':'no_inherited_action_chain','persistent_world_proven':False}
        if semantic_context or strict_subject_coverage:
            from three.scene_state_ledger import continuity_gate
            ledger_gate=continuity_gate(shots)
            if semantic_context or ledger_gate['status']=='visual_continuity_held':
                report['scene_state_ledger']=ledger_gate
            if ledger_gate['status']=='visual_continuity_held':
                report.setdefault('plan_status',report['status'])
                report['status']='visual_review_held'
        if strict_subject_coverage:
            from three.strict_subject_coverage import coverage_report
            coverage=coverage_report(raw,shots,meta)
            report['subject_coverage']=coverage
            if coverage['status']=='visual_review_held':
                report.setdefault('plan_status',report['status'])
                report['status']='visual_review_held'
        return complete(report)
    except ValueError as error:
        # Separate line diagnostics are explicitly non-authoritative. A
        # multi-line story may fail identity/world continuity even if every
        # line can plan by itself. Never silently drop those failed lines.
        report = {'status': 'plan_rejected', 'reason': str(error), 'quality_unknown': True,
                  'diagnostic_scope': 'independent lines; not a replacement full plan', 'lines': []}
        if semantic_context:report['semantic_context']={'status':'held_full_story','caption_rewritten':False}
        if strict_subject_coverage:
            from three.strict_subject_coverage import coverage_report
            report['subject_coverage']=coverage_report(raw)
        if not isinstance(raw, str) or len(raw) > 30000:
            return complete(report)
        lines = [(i, line.strip()) for i, line in enumerate(raw.replace('|','\n').splitlines(), 1)
                 if line.strip() and not line.lstrip().startswith('#')]
        for index, line in lines[:MAX_DIAGNOSTICS]:
            try:
                info = _summary(*build(line, **flags))
                row = {'line': index, 'status': 'isolated_plan_valid', 'routes': list(info['routes'])}
            except ValueError as issue:
                row = {'line': index, 'status': 'isolated_plan_rejected', 'reason': str(issue)}
            report['lines'].append(row)
        if len(lines) > MAX_DIAGNOSTICS:
            report['omitted_line_diagnostics'] = len(lines)-MAX_DIAGNOSTICS
        return complete(report)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('script', type=Path, help='Local user-authorized UTF-8 script (not uploaded)')
    parser.add_argument('--textured-lead', action='store_true')
    parser.add_argument('--textured-forest', action='store_true')
    parser.add_argument('--semantic-synonyms', action='store_true')
    parser.add_argument('--strict-subject-coverage', action='store_true',help='Hold known unsupported subject/action requirements even if generic planning succeeds')
    parser.add_argument('--semantic-route-hints', action='store_true',help='Advisory local exact route/alias evidence; never changes captions, plan or status')
    parser.add_argument('--semantic-context', action='store_true',help='Opt-in immediately adjacent exact solo actor continuation; no caption rewriting')
    parser.add_argument('--reviewed-recipe', action='store_true',help='Private local caption binding to an existing reviewed continuous source recipe; never live authorization')
    args = parser.parse_args()
    report = preflight(args.script.read_text(encoding='utf-8'),
                       textured_lead=args.textured_lead, textured_forest=args.textured_forest,
                       semantic_synonyms=args.semantic_synonyms, strict_subject_coverage=args.strict_subject_coverage, semantic_route_hints=args.semantic_route_hints, semantic_context=args.semantic_context, reviewed_recipe=args.reviewed_recipe)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['status'] == 'plan_valid_not_rendered' else 2

if __name__ == '__main__':
    raise SystemExit(main())
