"""Experimental civilian wardrobe combinations. No source motion/actions."""
from human_profiles import from_profile
VARIANTS={
    'denim':'male_casualsuit01',
    'jacket':'male_casualsuit05',
    'striped':'male_casualsuit03',
}
def candidate(profile,variant=None):
    choices=('jacket','denim') if profile.get('female') else ('jacket','striped','denim')
    if profile.get('role')!='lead':raise ValueError('Textured wardrobe only for the lead')
    if variant is None:variant=choices[int(profile['seed'])%len(choices)]
    if variant not in choices or variant not in VARIANTS:raise ValueError('Unverified wardrobe variant')
    params=from_profile(profile)
    # Preserve the already pinned body identity and facial settings.
    params.update(outfit=VARIANTS[variant],top='none',bottom='none',outfitTint='#ffffff',garmentStyles={},
                  shoes='shoes03' if variant=='jacket' else 'shoes04',
                  detail='high')
    return params
