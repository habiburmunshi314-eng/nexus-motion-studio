"""Exact dormant candidate closure; fail before rendering changed source."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parent
m=json.loads((ROOT/'rocketbox_door_push_chain_candidate_sources.json').read_text())
for name,record in m['files'].items():
 p=ROOT/name
 if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(ROOT):raise ValueError('Missing or escaped exact door candidate source '+name)
 b=p.read_bytes()
 if len(b)!=record['bytes'] or hashlib.sha256(b).hexdigest()!=record['sha256']:raise ValueError('Changed exact door candidate source '+name)
print('Exact dormant door source closure PASS',len(m['files']))
