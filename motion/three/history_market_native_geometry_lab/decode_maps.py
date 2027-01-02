from pathlib import Path
import json,hashlib
from PIL import Image
p=Path('maps');m=json.loads((p/'meta.json').read_text());out={}
assert len(m['output'])==45
for name,h in m['output'].items():
 f=p/name
 assert hashlib.sha256(f.read_bytes()).hexdigest()==h
 im=Image.open(f).convert('RGBA');assert im.size==(512,512)
 b=im.tobytes();(p/(name+'.rgba')).write_bytes(b);out[name]={'width':512,'height':512,'pngSha256':h,'rgbaSha256':hashlib.sha256(b).hexdigest()}
Path('decode_receipt.json').write_text(json.dumps(out,indent=2))
