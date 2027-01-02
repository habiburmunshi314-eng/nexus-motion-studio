"""Deterministic cast and population planning for reusable cinematic renderers.

Profiles describe fictional reconstructions, not factual likenesses. The script
seed is intentionally independent of location/camera/time. No network calls.
"""
import hashlib
import random
import re
import unicodedata


def _normalize(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def _seed(text):
    return int.from_bytes(hashlib.sha256(text.encode('utf-8')).digest()[:8], 'big')


def _has(text, pattern):
    return re.search(r'\b(?:' + pattern + r')\b', text, re.I) is not None


def _profile(raw, role='lead'):
    script = _normalize(raw)
    fingerprint = hashlib.sha256((script + '|cast|' + role).encode('utf-8')).hexdigest()
    rnd = random.Random(_seed(fingerprint))
    # Ordinary human appearance, intentionally variable across different stories.
    # The renderer uses these explicit values plus seed for the geometry.
    # Do not infer a person's ethnicity from location or claim likeness.
    female_first = re.search(r'\b(?:woman|girl|ladki|mahila|aurat|female|she)\b', script)
    male_first = re.search(r'\b(?:man|boy|aadmi|ladka|male|he)\b', script)
    female = bool(female_first and (not male_first or female_first.start() < male_first.start()))
    if not female_first and not male_first:
        female = bool(rnd.randrange(2))
    age_match = re.search(r'\b(1[0-9]|[2-8][0-9])\s*(?:saal\s+k[ia]|[- ]year[- ]old|years? old)\b', script)
    age = int(age_match.group(1)) if age_match else rnd.randint(23, 51)
    height = round(rnd.uniform(1.53, 1.87), 2)
    exact_height = re.search(r'\b(1\.0[0-9]|1\.[1-9][0-9]?)\s*(?:m|metre|meter|metres|meters)\s*(?:tall|lamba|lambi|height)\b', script)
    if exact_height:
        height = float(exact_height.group(1))
    elif _has(script, r'saadhe teen foot|3\.5 (?:foot|feet)|106 cm'):
        height = 1.06
    if _has(script, r'prehistoric|prachin insaan|stone age|ancient|samrat|kingdom|medieval|purane zamane'):
        wardrobe = 'historical'
    else:
        wardrobe = 'modern_neutral'
    def pick(colors):
        return int(colors[rnd.randrange(len(colors))], 16)
    return {
        'id': fingerprint[:16], 'seed': int(fingerprint[:8], 16), 'role': role,
        'height_m': height, 'age': age, 'female': female,
        'build': round(rnd.uniform(.83, 1.12), 3),
        'skin': pick(['915b40', 'b88061', '71472f', 'd1a27f', '9a6d51', 'd9b18d']),
        'hair': pick(['1b1718', '35251d', '56412d', '302a23', '684b35']),
        'wardrobe': wardrobe,
        'shirt': pick(['455b51', '5d533b', '685044', '334c60', '655e53', '3c3b3c']),
        'trousers': pick(['30352f', '35302b', '4a473e', '29404b']),
        'hair_style': rnd.choice(['short','long','cropped']) if female else rnd.choice(['short','cropped']),
    }


def population(text, site):
    """Count background actors only; never count the protagonist as a crowd."""
    t = _normalize(text)
    if _has(t, r'empty|deserted|abandoned|akela|akeli|alone|khaali|khali|sunsaan|no people|no crowd|bina logon|koi nahi'):
        return 0
    if _has(t, r'bheed|bheedh|crowd|crowded|busy market|marketplace|market|bazaar|mela|station|railway station|vyast|packed street|hundreds of people'):
        return 32 if site in ('city','village','forest','room','library','road') else 14
    if site == 'city':
        return 10
    if site == 'village':
        return 5
    return 0


def annotate(raw, shots):
    lead = _profile(raw)
    if any(s.get('stationary_track') for s in shots):lead['appearance_version']='clear-eyes-v1'
    # The same exact descriptor object is copied into each planned actor shot;
    # never regenerate it as the camera/lighting/weather changes.
    person_words = r'person|man|woman|girl|boy|human|people|character|aadmi|insaan|ladki|ladka|mahila|aurat|log|saathi|walk\w*|paidal|chal\w*|guzar\w*|daud\w*|daur\w*|bhaag\w*|bhag\w*|run\w*|jog\w*'
    continue_words = r'woh|wo|usne|she|he|they|saathi'
    last_visible = False
    for shot in shots:
        text = shot['text']
        site = shot['location']
        scene = shot['scene']
        visible = shot.get('stationary_track') is not None or shot.get('rocketbox_clip') is not None or scene == 'walk' or _has(text, person_words) or (last_visible and _has(text, continue_words))
        if site == 'space' or scene in ('card','blackhole','satellite') or shot.get('quiet_city') is True or shot.get('dune_illustration') is True or shot.get('historical_town') is True or shot.get('road_vehicle') or shot.get('ocean_route') or shot.get('waterfall_route') or shot.get('steam_rail') or shot.get('civilian_aircraft') or shot.get('city_bus') or shot.get('civilian_ferry') or shot.get('sailing_yacht') or shot.get('orbital_visual') or shot.get('bicycle_route') or shot.get('carriage_route') or shot.get('articulated_truck_route') or shot.get('windmill_route') or shot.get('autumn_route') or shot.get('rain_route') or shot.get('rbc_route') or shot.get('volcano_route') or shot.get('medaka_route'):
            visible = False
        count=0 if shot.get('quiet_city') is True or shot.get('dune_illustration') is True or shot.get('historical_town') is True or shot.get('road_vehicle') or shot.get('ocean_route') or shot.get('waterfall_route') or shot.get('steam_rail') or shot.get('civilian_aircraft') or shot.get('city_bus') or shot.get('civilian_ferry') or shot.get('sailing_yacht') or shot.get('orbital_visual') or shot.get('bicycle_route') or shot.get('carriage_route') or shot.get('articulated_truck_route') or shot.get('rocketbox_clip') or shot.get('windmill_route') or shot.get('autumn_route') or shot.get('rain_route') or shot.get('rbc_route') or shot.get('volcano_route') or shot.get('medaka_route') else population(text,site)
        # Generic group narration is background pedestrians only, unless an
        # individual or story pronoun is actually mentioned.
        if count and _has(text,r'bheed|bheedh|crowd|people|log') and not _has(text,r'person|man|woman|girl|boy|aadmi|insaan|ladki|ladka|mahila|aurat|character|woh|wo|she|he|usne|saathi'):
            visible=False
        shot['actor_profile'] = dict(lead) if visible else None
        shot['crowd_count'] = count
        last_visible = visible
    return shots
