"""Bounded scene-intent IR. Pure data, no parser/renderer/asset permissions.

A future planner can emit the explicit JSON input. Compiling does not establish
terrain support, rig, camera clearance, collision or visual quality evidence.
Never executes prose or routes the result into current production workers.
"""
from __future__ import annotations
from copy import deepcopy
from hashlib import sha256
import json
import math
import re

VERSION = "procedural-scene-intent-v1"
FPS = 30
MAX_TICKS = 9000
ID = re.compile(r"[a-z][a-z0-9_-]{0,63}\Z")
PALETTE = {"earth", "olive", "ochre", "slate", "cream", "burgundy", "charcoal"}
BIOMES = {"temperate_forest", "tropical_forest", "mountains", "grassland"}
ERAS = {"prehistoric", "ancient", "medieval", "early_modern", "modern"}
OBJECTS = {"tree", "boulder", "hut", "bench", "well", "wooden_cart"}
CAMERAS = {"fixed", "dolly"}

def _require(ok, label):
    if not ok:
        raise ValueError(label)

def _fields(x, names, label):
    _require(type(x) is dict and set(x) == set(names.split()), f"{label}: invalid fields")

def _num(x, low, up, label):
    _require(type(x) in (int, float) and low <= x <= up and math.isfinite(x), f"{label}: invalid number")

def _int(x, low, up, label):
    _require(type(x) is int and low <= x <= up, f"{label}: invalid integer")

def _id(x, label):
    _require(type(x) is str and ID.fullmatch(x), f"{label}: invalid ID")

def _choice(x, choices, label):
    _require(type(x) is str and x in choices, f"{label}: unsupported value")

def _list(x, low, high, label):
    _require(type(x) is list and low <= len(x) <= high, f"{label}: invalid list")

def _point(x, limit, label):
    _require(type(x) is list and len(x) == 3, f"{label}: invalid coordinate")
    for n in x:
        _num(n, -limit, limit, label)

def _text(x, label, limit):
    _require(type(x) is str and 0 < len(x.strip()) <= limit
             and len(x) <= limit and all(c.isprintable() or c == "\n" for c in x),
             f"{label}: invalid plain caption/text")

def _digest(x):
    return sha256(json.dumps(x, sort_keys=True, ensure_ascii=False, allow_nan=False,
                             separators=(",", ":")).encode()).hexdigest()

def _pose(x, world, label):
    _fields(x, "xz_m yaw_rad", label)
    p = x["xz_m"]
    _require(type(p) is list and len(p) == 2, f"{label}: invalid ground reference")
    for n in p:
        _num(n, -world["extent_m"]/2, world["extent_m"]/2, label)
    _num(x["yaw_rad"], -math.pi, math.pi, label)

def _angle(a, b):
    return abs(math.atan2(math.sin(a-b), math.cos(a-b)))

def _same_pose(a, b):
    return a["xz_m"] == b["xz_m"] and _angle(a["yaw_rad"], b["yaw_rad"]) < 1e-8

def _world(w):
    _fields(w, "id seed biome era extent_m distance_m relief_m vegetation_cover water sky objects", "world")
    _id(w["id"], "world")
    _int(w["seed"], 0, 2**32-1, "seed")
    _choice(w["biome"], BIOMES, "biome")
    _choice(w["era"], ERAS, "era")
    _num(w["extent_m"], 12, 500, "extent")
    _num(w["distance_m"], w["extent_m"], 8000, "distance")
    _num(w["relief_m"], 0, 500, "relief")
    _num(w["vegetation_cover"], 0, 1, "vegetation cover")
    _choice(w["water"], {"none", "stream", "pond"}, "water")
    _choice(w["sky"], {"day", "overcast", "dusk"}, "sky")
    _list(w["objects"], 0, 128, "static objects")
    seen = set()
    for o in w["objects"]:
        _fields(o, "id kind xz_m yaw_rad scale", "object")
        _id(o["id"], "object")
        _require(o["id"] not in seen, "Duplicate object in world")
        seen.add(o["id"])
        _choice(o["kind"], OBJECTS, "object kind")
        _pose({"xz_m": o["xz_m"], "yaw_rad": o["yaw_rad"]}, w, "object anchor")
        _num(o["scale"], 0.25, 5, "object scale")
    # All objects exist from world initialization; not invented at a later shot.

def _actor(a):
    _fields(a, "id style body height_m age_band palette hair face_detail seed", "actor")
    _id(a["id"], "actor")
    _choice(a["style"], {"realistic"}, "actor style")
    _choice(a["body"], {"slender", "average", "stocky"}, "actor body")
    _num(a["height_m"], 1.2, 2.2, "actor height")
    _choice(a["age_band"], {"young_adult", "adult", "older_adult"}, "age band")
    _choice(a["palette"], PALETTE, "wardrobe palette")
    _choice(a["hair"], {"short", "long", "bald", "tied"}, "hair")
    _choice(a["face_detail"], {"subtle", "fine"}, "face detail")
    _int(a["seed"], 0, 2**32-1, "cast seed")

def _action(a, world, label):
    _fields(a, "kind ticks start end", label)
    _choice(a["kind"], {"idle", "walk", "turn"}, "action")
    _int(a["ticks"], 1, MAX_TICKS, "action ticks")
    _pose(a["start"], world, "action start")
    _pose(a["end"], world, "action end")
    d = math.dist(a["start"]["xz_m"], a["end"]["xz_m"])
    angle = _angle(a["start"]["yaw_rad"], a["end"]["yaw_rad"])
    seconds = a["ticks"] / FPS
    if a["kind"] == "idle":
        _require(_same_pose(a["start"], a["end"]), "Idle must keep root and yaw")
    elif a["kind"] == "turn":
        _require(d < 1e-8 and 0 < angle <= seconds * 2.5, "Invalid grounded turn speed or displacement")
    elif a["kind"] == "walk":
        _require(0 < d <= seconds * 2.2, "Invalid planned walking speed")
        dx, dz = (v-u for u,v in zip(a["start"]["xz_m"], a["end"]["xz_m"]))
        heading = math.atan2(dx, dz)  # +Z forward, +Y up
        _require(_angle(a["start"]["yaw_rad"], heading) <= 0.25 and
                 _angle(a["end"]["yaw_rad"], heading) <= 0.25, "Walk heading not aligned with path")

def _camera(c, w, duration):
    _fields(c, "kind focal_mm start_m end_m look_at_m", "camera")
    _choice(c["kind"], CAMERAS, "camera")
    _num(c["focal_mm"], 18, 100, "camera focal length")
    for k in ("start_m", "end_m", "look_at_m"):
        _point(c[k], w["distance_m"], f"camera {k}")
    _require(c["start_m"][1] > 0 and c["end_m"][1] > 0, "Camera height must be positive")
    for k in ("start_m", "end_m"):
        _require(math.dist(c[k], c["look_at_m"]) > 0.2, "Camera at target")
    delta = math.dist(c["start_m"], c["end_m"])
    _require(delta <= duration / FPS * 30, "Excessive planned camera speed")
    _require((delta == 0) == (c["kind"] == "fixed"), "Camera type contradicts displacement")

def compile_intent(spec):
    """Return bounded deterministic plan and explicit native proof obligations.

    World transitions are cuts, not simulated travel. Revisiting a world must
    preserve every actor's last ground pose; no invisible travel, teleport or
    outfit change. Ground xz references have deliberately unspecified y:
    renderer must derive the actual surface, verify contact and collisions.
    """
    _fields(spec, "version story_id fps worlds actors shots", "intent")
    _require(spec["version"] == VERSION, "Unsupported intent version")
    _id(spec["story_id"], "story")
    _require(type(spec["fps"]) is int and spec["fps"] == FPS, "Only 30 FPS supported")
    _list(spec["worlds"], 1, 16, "worlds")
    _list(spec["actors"], 0, 32, "actors")
    _list(spec["shots"], 1, 128, "shots")
    worlds, actors, actor_designs = {}, {}, set()
    for w in spec["worlds"]:
        _world(w)
        _require(w["id"] not in worlds, "Duplicate world ID")
        worlds[w["id"]] = w
    for a in spec["actors"]:
        _actor(a)
        _require(a["id"] not in actors, "Duplicate actor ID")
        design = _digest({k:v for k,v in a.items() if k != "id"})
        _require(design not in actor_designs, "Duplicate cast design across identities")
        actor_designs.add(design)
        actors[a["id"]] = a
    seen_shots, active_worlds, seen_actors, last_pose, clocks = set(), set(), set(), {}, {}
    compiled, offset, previous = [], 0, None
    for s in spec["shots"]:
        _fields(s, "id world_id transition caption ticks cast camera", "shot")
        _id(s["id"], "shot")
        _require(s["id"] not in seen_shots, "Duplicate shot")
        seen_shots.add(s["id"])
        _id(s["world_id"], "world reference")
        _require(s["world_id"] in worlds, "Unknown world reference")
        world = worlds[s["world_id"]]
        wid = world["id"]
        active_worlds.add(wid)
        _choice(s["transition"], {"cut", "continuous"}, "shot transition")
        _require(s["transition"] == "cut" or previous == wid, "Continuous transition across worlds")
        _text(s["caption"], "caption", 1000)
        _int(s["ticks"], 1, MAX_TICKS, "shot ticks")
        _require(offset + s["ticks"] <= MAX_TICKS, "Story exceeds frame limit")
        _camera(s["camera"], world, s["ticks"])
        _list(s["cast"], 0, 32, "shot cast")
        previous_cast = {aid for (known_world,aid) in last_pose if known_world == wid}
        cast_ids = set()
        cast_tracks = []
        for track in s["cast"]:
            _fields(track, "actor_id actions", "cast track")
            aid = track["actor_id"]
            _id(aid, "cast reference")
            _require(aid in actors and aid not in cast_ids, "Unknown or duplicate actor track")
            cast_ids.add(aid)
            seen_actors.add(aid)
            _list(track["actions"], 1, 128, "actions")
            key = (wid, aid)
            cursor, action_track = 0, []
            for action in track["actions"]:
                _action(action, world, "action")
                if key in last_pose:
                    _require(_same_pose(last_pose[key], action["start"]), "Actor teleports or turns across action boundary")
                last_pose[key] = action["end"]
                action_track.append({**deepcopy(action), "start_tick": cursor, "end_tick": cursor + action["ticks"]})
                cursor += action["ticks"]
            _require(cursor == s["ticks"], "Actor action timeline must cover whole shot")
            cast_tracks.append({"actor_id": aid, "design_sha256": _digest(actors[aid]),
                                "actions": action_track})
        # Previously introduced actors may not silently disappear from the same
        # persistent world in this bounded IR (cuts to other worlds are allowed).
        if wid in clocks:
            _require(previous_cast == cast_ids, "Actor appears or disappears from persistent world")
        if s["transition"] == "continuous":
            _require(s["camera"]["start_m"] == compiled[-1]["camera"]["end_m"] and
                     s["camera"]["focal_mm"] == compiled[-1]["camera"]["focal_mm"] and
                     s["camera"]["look_at_m"] == compiled[-1]["camera"]["look_at_m"],
                     "Continuous camera boundary is discontinuous")
        wstart = clocks.get(wid, 0)
        compiled.append({"id": s["id"], "world_id": wid, "world_sha256": _digest(world),
                         "transition": s["transition"], "caption": s["caption"],
                         "start_tick": offset, "end_tick": offset + s["ticks"],
                         "world_start_tick": wstart, "world_end_tick": wstart + s["ticks"],
                         "cast": cast_tracks, "camera": deepcopy(s["camera"])})
        offset += s["ticks"]
        clocks[wid] = wstart + s["ticks"]
        previous = wid
    _require(active_worlds == set(worlds), "Unused world declarations")
    _require(seen_actors == set(actors), "Unused actor declarations")
    return {"version": VERSION, "story_id": spec["story_id"], "fps": FPS,
            "total_ticks": offset, "input_sha256": _digest(spec),
            "worlds": deepcopy(worlds), "actors": deepcopy(actors), "shots": compiled,
            "status": "intent_compiled_native_review_required",
            "render_authorized": False,
            "required_native_evidence": [
                "procedural_geometry_and_material_manifest", "actual_terrain_surface_and_object_support",
                "stable_actor_mesh_wardrobe_and_rig_hashes", "actual_world_object_persistence",
                "actor_motion_ground_contact_and_collision", "native_pose_transition_and_no_teleport",
                "camera_target_visibility_and_clearance", "representative_frame_visual_review",
                "source_and_asset_license_manifest"]}

def compile_batch(specs):
    """Require distinct story IDs and actor designs across independent stories."""
    _list(specs, 1, 5, "story batch")
    plans, stories, cast_designs = [], set(), set()
    for spec in specs:
        plan = compile_intent(spec)
        _require(plan["story_id"] not in stories, "Duplicate story ID")
        stories.add(plan["story_id"])
        for a in plan["actors"].values():
            design = _digest({k:v for k,v in a.items() if k != "id"})
            _require(design not in cast_designs, "Actor design reused across stories")
            cast_designs.add(design)
        plans.append(plan)
    return plans
