#!/usr/bin/env python3
"""Exact MIT Rocketbox models; per-file pin + range ZIP extraction.
The released mid archive is 107 MB, but only selected members are fetched
via HTTP byte ranges. Cache valid individual assets and fall back to a
one-time full archive download only if the CDN refuses valid range access.
No runtime browser network requests and no wholesale media import."""
from __future__ import annotations
import argparse,hashlib,io,json,os,shutil,time,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PINS=json.loads((ROOT/'rocketbox_pins.json').read_text())
HEADERS={'User-Agent':'NEXUS-asset-provisioner/1','Accept-Encoding':'identity'}
def valid(p,rec):
    return p.is_file() and p.stat().st_size==rec['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==rec['sha256']
def atomic_verified(data,dest,rec):
    if len(data)!=rec['bytes'] or hashlib.sha256(data).hexdigest()!=rec['sha256']:raise ValueError('Changed exact asset: '+dest.name)
    dest.parent.mkdir(parents=True,exist_ok=True);tmp=dest.with_suffix('.part')
    tmp.write_bytes(data);os.replace(tmp,dest)
def request(url,headers=None):return urllib.request.urlopen(urllib.request.Request(url,headers={**HEADERS,**(headers or {})}),timeout=90)
class RangeUnsupported(Exception):pass
class RemoteRange(io.RawIOBase):
    """Seekable ZIP reader with bounded HTTP ranges, never trust remote CRC alone."""
    def __init__(self,rec,block=524288):
        self.url=rec['url'];self.total=rec['bytes'];self.pos=0;self.block=block;self.buf=b'';self.base=0;self.transferred=0;self.resolved=None
    def seekable(self):return True
    def readable(self):return True
    def tell(self):return self.pos
    def seek(self,offset,whence=io.SEEK_SET):
        if whence==io.SEEK_CUR:offset+=self.pos
        elif whence==io.SEEK_END:offset+=self.total
        elif whence!=io.SEEK_SET:raise ValueError('Bad whence')
        if offset<0:raise ValueError('Bad offset')
        self.pos=offset;return self.pos
    def read(self,n=-1):
        if n<0:n=self.total-self.pos
        n=min(n,self.total-self.pos)
        if n<=0:return b''
        if not self.base<=self.pos or self.pos+n>self.base+len(self.buf):
            begin=(self.pos//self.block)*self.block
            end=min(self.total-1,max(begin+self.block-1,self.pos+n-1))
            if end-begin+1>8*1024*1024:raise ValueError('Unexpected large selective archive read')
            hdr={'Range':f'bytes={begin}-{end}'}
            last=None
            # Signed redirect URL is used only within this process.
            for attempt in range(3):
                try:
                    with request(self.resolved or self.url,hdr) as response:
                        if response.status!=206 or response.headers.get('Content-Range')!=f'bytes {begin}-{end}/{self.total}':raise RangeUnsupported('CDN did not return the exact requested range')
                        self.resolved=response.geturl();data=response.read(end-begin+2)
                    if len(data)!=end-begin+1:raise IOError('Incomplete selected archive range')
                    self.buf=data;self.base=begin;self.transferred+=len(data);break
                except RangeUnsupported:raise
                except Exception as e:
                    last=e;self.resolved=None
                    if attempt==2:raise RangeUnsupported('Selective archive range unavailable') from last
                    time.sleep(2**attempt)
        data=self.buf[self.pos-self.base:self.pos-self.base+n]
        self.pos+=len(data);return data
def verified_archive(cache,name,rec):
    file=cache/name
    if file.exists():
        if not valid(file,rec):raise ValueError('Changed cached archive '+name)
        return file
    cache.mkdir(parents=True,exist_ok=True);tmp=file.with_suffix('.part');last=None
    for i in range(3):
        try:
            with request(rec['url']) as response,tmp.open('wb') as out:
                total=0
                while chunk:=response.read(131072):
                    total+=len(chunk)
                    if total>rec['bytes']:raise IOError('Oversized archive')
                    out.write(chunk)
            if not valid(tmp,rec):raise ValueError('Changed full archive '+name)
            os.replace(tmp,file);return file
        except Exception as e:
            tmp.unlink(missing_ok=True);last=e
            if i==2:raise
            time.sleep(2**i)
    raise last
def extract_verified(z,records,dest):
    for rec in records:
        name=rec['file']
        if Path(name).name!=name or not name.endswith('.glb'):raise ValueError('Unexpected archive member')
        out=dest/name
        if valid(out,rec):continue
        info=z.getinfo(name)
        if info.file_size!=rec['bytes'] or info.flag_bits&1 or info.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):raise ValueError('Unexpected pinned ZIP member '+name)
        # zipfile validates decompression/CRC; SHA256 validates exact approved GLB bytes.
        atomic_verified(z.read(info),out,rec)
def prepare_group(name,records,dest,cache):
    missing=[r for r in records if not valid(dest/r['file'],r)]
    if not missing:return 0
    rec=PINS['archives'][name];local=cache/name
    if local.exists():
        with zipfile.ZipFile(verified_archive(cache,name,rec)) as z:extract_verified(z,missing,dest)
        return 0
    if name.endswith('-mid.zip'):
        try:
            with RemoteRange(rec) as r:
                with zipfile.ZipFile(r) as z:extract_verified(z,missing,dest)
                print('Verified selective Rocketbox archive bytes:',r.transferred,flush=True)
                return r.transferred
        except RangeUnsupported as e:
            print('Selective request unavailable; caching single pinned full archive:',str(e),flush=True)
    file=verified_archive(cache,name,rec)
    with zipfile.ZipFile(file) as z:extract_verified(z,missing,dest)
    return rec['bytes']
def prepare_pickup(dest,cache):
    # Donor pack is small; exact full ZIP verification once in preparation, then
    # only two audited GLBs + source CC0 notice enter the cast artifact.
    spec=json.loads((ROOT/'rocketbox_pickup_pins.json').read_text())
    records=spec['members'];missing=[r for r in records if not valid(dest/r['file'],r)]
    if not missing:return
    archive=spec['archive'];local=verified_archive(cache,archive['file'],archive)
    with zipfile.ZipFile(local) as z:
        for rec in missing:
            if Path(rec['file']).name!=rec['file']:raise ValueError('Unsafe pickup target path')
            info=z.getinfo(rec['path'])
            if info.file_size!=rec['bytes'] or info.flag_bits&1 or info.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):raise ValueError('Unexpected pickup archive member')
            atomic_verified(z.read(info),dest/rec['file'],rec)
def prepare_environment(root):
    for r in json.loads((ROOT/'rocketbox_environment_pins.json').read_text()):
        p=root/r['file']
        if valid(p,r):continue
        url=r.get('url') or ('https://tevy.dev'+r['path'])
        for retry in range(3):
            try:
                with request(url) as response:data=response.read(r['bytes']+1)
                atomic_verified(data,p,r);break
            except Exception:
                if retry==2:raise
                time.sleep(2**retry)
def prepare(dest,cache,selected=None,environment=True):
    selected=sorted(set(selected or PINS['models']))
    if not selected or any(x not in PINS['models'] for x in selected):raise ValueError('Only exact approved actor assets')
    cache.mkdir(parents=True,exist_ok=True);dest.mkdir(parents=True,exist_ok=True)
    models=[PINS['models'][x] for x in selected];sexes=sorted({x['sex'] for x in models})
    n=prepare_group('rocketbox-threejs-mid.zip',models,dest,cache)
    n+=prepare_group('rocketbox-threejs-animations.zip',[PINS['animations'][x] for x in sexes],dest,cache)
    for name,h in [('MICROSOFT-ROCKETBOX-MIT.md',PINS['source']['upstreamLicenseSha256']),('ROCKETBOX-THREEJS-MIT.md',PINS['source']['loaderLicenseSha256'])]:
        src=ROOT/'notice'/name
        if hashlib.sha256(src.read_bytes()).hexdigest()!=h:raise ValueError('Changed license text')
        shutil.copyfile(src,dest/name)
    shutil.copyfile(ROOT/'notice'/'ROCKETBOX-CREDITS.md',dest/'ROCKETBOX-CREDITS.md')
    if environment:prepare_environment(dest.parent)
    print('Verified',len(models),'exact Rocketbox actors and',len(sexes),'clip sets; network archive bytes',n,flush=True)
    return n
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--assets',type=Path,default=ROOT/'assets'/'rocketbox');p.add_argument('--cache',type=Path,default=ROOT/'.rocketbox_cache');p.add_argument('--avatar',action='append');p.add_argument('--plan',type=Path);p.add_argument('--no-environment',action='store_true');p.add_argument('--environment-only',action='store_true')
    a=p.parse_args();selected=a.avatar;pickup_needed=False
    if a.environment_only:
        prepare_environment(a.assets.parent);print('Verified exact clearing environment');raise SystemExit(0)
    if a.plan:
        plan=json.loads(a.plan.read_text());shots=plan if isinstance(plan,list) else plan.get('shots') or plan.get('plan')
        if not isinstance(shots,list):raise ValueError('Unrecognized plan shape')
        selected=sorted({q['rocketbox_asset'] for q in shots if q.get('rocketbox_version') in ('rocketbox-stationary-v1','rocketbox-walk-v1','rocketbox-seat-v1','rocketbox-sit-idle-v1','rocketbox-pickup-v1')})
        pickup_needed=any(q.get('rocketbox_version')=='rocketbox-pickup-v1' for q in shots)
        if not selected:print('No Rocketbox route in plan; skipping');raise SystemExit(0)
    prepare(a.assets,a.cache,selected,not a.no_environment)
    if pickup_needed:prepare_pickup(a.assets,a.cache)
