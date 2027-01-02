"""Source and persisted actual native geometry evidence gate. No raster."""
from pathlib import Path
import argparse,hashlib,json
ROOT=Path(__file__).resolve().parent
MANIFEST_SHA='6fb3080366381a35dc3552d6349167617dbc981fbd15705613c41fa4efe8e2a6'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_manifest(path=ROOT/'dependency_manifest.json'):
    if path.is_symlink() or sha(path)!=MANIFEST_SHA:raise ValueError('Changed source manifest')
    return json.loads(path.read_text())
def verify(root,metrics):
    m=verify_manifest()
    for base,group in [(ROOT,m['localSources']),(root,m['stageDependencies'])]:
        for n,h in group.items():
            a=Path(n);q=base/a
            if a.is_absolute() or '..' in a.parts or q.is_symlink() or sha(q)!=h:raise ValueError('Changed pinned source '+n)
    inp=root/'native_input.json'
    if sha(inp)!=m['nativeInputSHA'] or sha(metrics)!=m['actualGeometryMetricsSHA']:raise ValueError('Changed exact prior actual proof')
    d=json.loads(inp.read_text());mat=d['materials'];g=json.loads(metrics.read_text())
    if hashlib.sha256(json.dumps(mat,sort_keys=True,separators=(',',':')).encode()).hexdigest()!=m['materialCanonicalSHA'] or len(mat['output'])!=45:raise ValueError('Material provenance mismatch')
    for n,h in mat['output'].items():
        if Path(n).name!=n or sha(root/'maps'/n)!=h:raise ValueError('Changed material bytes')
    if d['plan']['seed']!=2138 or g['joinedBearingChecks']!=2*(g['joinedPosts']+g['braceCount']) or g['joinedApertureRays']<500 or g['actualWallRayChecks']!=d['facade']['metrics']['opening_sample_checks'] or g['supportChecks']!=431 or g['mantle']['maxProtected']!=0 or g['distant']['maxGroundError']!=0 or g['distant']['minTownClearance']<=3 or len(g['best']['visible'])<4:raise ValueError('Persisted actual geometry gate failed')
    return g
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--preview-dir',type=Path,required=True);ap.add_argument('--metrics',type=Path,required=True);a=ap.parse_args();cwd=Path.cwd().resolve()
    if not a.preview_dir.resolve().is_relative_to(cwd) or not a.metrics.resolve().is_relative_to(cwd):raise ValueError('Isolated workspace only')
    g=verify(a.preview_dir,a.metrics)
    print('Verified exact source, material, input, and actual geometry proof. No raster.')
if __name__=='__main__':main()
