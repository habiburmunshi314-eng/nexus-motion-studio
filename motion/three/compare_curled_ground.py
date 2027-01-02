"""Compare a six-frame candidate with five reused real baseline samples."""
import json,sys,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
base,curled=map(Path,sys.argv[1:3]);raw=json.loads((base/'manifest.json').read_text());candidate=json.loads((curled/'manifest.json').read_text())
b={r['n']:r for r in raw['results']['rendered']};c={r['stationary']['frame']:r for r in candidate['rows']['curled']['samples']}
frames=[0,35,127,174,204]
for n in frames:
 assert b[n]['modelSha256']==c[n]['modelSha256'] and b[n]['actor']==c[n]['actor'] and b[n]['pose']==c[n]['pose'],('Pose changed',n)
sheet=Image.new('RGB',(1350,960))
for i,n in enumerate(frames):
 for j,(folder,kind) in enumerate(((base,'rendered'),(curled,'curled'))):
  sheet.paste(Image.open(folder/f'{kind}_{n}.jpg').resize((270,480)),(i*270,j*480))
sheet.save(curled/'comparison.jpg',quality=94)
world=candidate['rows']['curled']['world'];summary={'matched_pose_samples':frames,'candidate_samples':len(c),'min_visibility':min(r['visibility']['ratio'] for r in c.values()),'triangles':c[0]['triangles'],'fixed_camera_change_pct':candidate['rows']['curled']['fixed_camera_change_pct'],'world':world,'comparison_sha256':hashlib.sha256((curled/'comparison.jpg').read_bytes()).hexdigest()}
(curled/'comparison_manifest.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
