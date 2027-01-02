"""Provision exact independent CC0 Tevy historical tower windmill GLB, no demo assets."""
from pathlib import Path
import hashlib,urllib.request,json,time,os
ROOT=Path(__file__).resolve().parent
PIN=json.loads((ROOT/'windmill_pins.json').read_text())
DEST=ROOT/'assets'/'windmill'/'windmill-v2-lod0.glb'
def exact(path):
    return path.is_file() and path.stat().st_size==PIN['bytes'] and hashlib.sha256(path.read_bytes()).hexdigest()==PIN['sha256']
def ensure():
    if (PIN['license'],PIN['version'],PIN['slug'],PIN['sha256'],PIN['bytes'],PIN['url'])!=('CC0-1.0',2,'windmill','8a2346b7069b2e5af21b057d5f571befe36c6e814e67c1daab6a9a209c47308f',2537764,'https://tevy.dev/models/windmill/v2/lod0.glb'):raise ValueError('Windmill metadata pin changed')
    DEST.parent.mkdir(parents=True,exist_ok=True)
    if exact(DEST):print('Exact Tevy CC0 windmill already present',DEST.name);return
    if DEST.exists():raise ValueError('Existing windmill GLB does not match authorized asset')
    tmp=DEST.with_suffix('.part')
    for attempt in range(3):
        try:
            req=urllib.request.Request(PIN['url'],headers={'User-Agent':'NEXUS-asset-provisioner/1'})
            with urllib.request.urlopen(req,timeout=90) as response,tmp.open('wb') as out:
                total=0
                while chunk:=response.read(65536):
                    total+=len(chunk)
                    if total>PIN['bytes']:raise ValueError('Oversized windmill asset')
                    out.write(chunk)
            if not exact(tmp):raise ValueError('Incorrect windmill GLB checksum or length')
            os.replace(tmp,DEST);break
        except Exception:
            tmp.unlink(missing_ok=True)
            if attempt==2:raise
            time.sleep(2**attempt)
    print('Exact Tevy CC0 windmill provisioned',DEST.name)
if __name__=='__main__':ensure()
