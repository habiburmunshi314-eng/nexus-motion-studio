"""Lab-only, reproducible character asset build. Pinned source and CC0 assets."""
from pathlib import Path, PurePosixPath
import hashlib, json, os, shutil, subprocess, urllib.request, zipfile
ROOT = Path(__file__).resolve().parent
GEN = ROOT/'vendor'/'ara-human'
GEN_REPO = 'https://github.com/olatunde85/3d-gen.git'
GEN_COMMIT = '3d78dcad462feeeb64db7fe667a7c34105a10a45'
MH_REPO = 'https://github.com/makehumancommunity/makehuman.git'
MH_COMMIT = 'a8bc2d54ff0ac92e78ff71431b1023eda42bf482'
ZIP_URL = 'https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip'
ZIP_SHA256 = 'b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107'
def run(*args,cwd=None):
    subprocess.run(args,cwd=cwd,check=True)
def checkout(dst,remote,commit,paths):
    if not (dst/'.git').exists():
        dst.mkdir(parents=True,exist_ok=True)
        run('git','init','-q',cwd=dst)
        run('git','remote','add','origin',remote,cwd=dst)
        run('git','fetch','--filter=blob:none','--depth=1','origin',commit,cwd=dst)
        run('git','sparse-checkout','init','--cone',cwd=dst)
        run('git','sparse-checkout','set',*paths,cwd=dst)
        run('git','checkout','--detach','FETCH_HEAD',cwd=dst)
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=dst,text=True).strip()!=commit:
        raise ValueError('Unexpected source revision: '+str(dst))
def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def provision():
    checkout(GEN,GEN_REPO,GEN_COMMIT,['src','scripts'])
    if 'MIT License' not in (GEN/'LICENSE').read_text() or 'CC0 1.0 Universal' not in (GEN/'scripts/ASSETS_LICENSE.txt').read_text():
        raise ValueError('Missing expected generator code/asset license')
    vendor=GEN/'vendor'
    checkout(vendor/'mh',MH_REPO,MH_COMMIT,['makehuman/data'])
    archive=vendor/'dl'/'sys.zip'
    archive.parent.mkdir(parents=True,exist_ok=True)
    if not archive.is_file():
        part=archive.with_suffix('.part')
        with urllib.request.urlopen(ZIP_URL,timeout=180) as response,part.open('wb') as out:
            shutil.copyfileobj(response,out)
        if digest(part)!=ZIP_SHA256: raise ValueError('System asset hash mismatch')
        part.replace(archive)
    if digest(archive)!=ZIP_SHA256:raise ValueError('Cached system asset hash mismatch')
    target=vendor/'sys'
    stamp=target/'.nexus_verified_sha256'
    if not stamp.exists() or stamp.read_text()!=ZIP_SHA256:
        temp=vendor/'sys-extract'
        if temp.exists():shutil.rmtree(temp)
        temp.mkdir()
        with zipfile.ZipFile(archive) as z:
            if len(z.infolist())>10000 or sum(x.file_size for x in z.infolist())>2_000_000_000:
                raise ValueError('Unexpected archive size')
            for member in z.infolist():
                p=PurePosixPath(member.filename)
                if p.is_absolute() or '..' in p.parts or '\\' in member.filename or ((member.external_attr>>16)&0o170000)==0o120000:
                    raise ValueError('Unsafe archive entry')
            z.extractall(temp)
        if not (temp/'skins').is_dir():raise ValueError('Expected system asset root missing')
        if target.exists():shutil.rmtree(target)
        temp.replace(target)
        stamp.write_text(ZIP_SHA256)
    run('npm','--cache',str(ROOT/'vendor'/'.npm-cache'),'ci','--ignore-scripts','--no-audit','--no-fund',cwd=GEN)
    run('node','--import','tsx','scripts/build-assets.ts',cwd=GEN)
    catalog=json.loads((GEN/'public/assets/catalog.json').read_text())
    print('Pinned character catalog keys:',list(catalog))
    (GEN/'public/assets/nexus_provenance.json').write_text(json.dumps({'generator':GEN_REPO,'generator_commit':GEN_COMMIT,'makehuman':MH_REPO,'makehuman_commit':MH_COMMIT,'system_assets_url':ZIP_URL,'system_assets_sha256':ZIP_SHA256,'code_license':'MIT','assets_license':'CC0-1.0'},indent=2))
if __name__=='__main__':provision()
