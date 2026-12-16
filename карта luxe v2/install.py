"""Create an installation overlay for the original v1.0 Android cache. No in-place edits."""
from pathlib import Path
import argparse, shutil, struct, hashlib, sys

ROOT=Path(__file__).resolve().parent

def entries(blob):
    if blob[:4]!=b'VER2':
        raise ValueError('Expected plain GTA SA VER2 archive')
    n=struct.unpack_from('<I',blob,4)[0]
    end=8+n*32
    if end>len(blob):
        raise ValueError('Truncated directory')
    for off,size,alt,name in struct.iter_unpack('<IHH24s',blob[8:end]):
        if not size or off*2048<end or (off+size)*2048>len(blob):
            raise ValueError(f'Invalid IMG entry {name}')
        yield name.split(b'\0')[0],off,size,alt

def merge(old,extra):
    parts=[list(entries(blob)) for blob in (old,extra)]
    if set(r[0].lower() for r in parts[0]) & set(r[0].lower() for r in parts[1]):
        raise ValueError('Name conflict. Start with a clean cache.')
    n=sum(map(len,parts))
    header=bytearray(struct.pack('<4sI',b'VER2',n))
    pos=(8+n*32+2047)//2048
    payload=bytearray()
    for blob,rows in zip([old,extra],parts):
        for name,off,size,alt in rows:
            header.extend(struct.pack('<IHH24s',pos,size,alt,name))
            payload.extend(blob[off*2048:(off+size)*2048])
            pos+=size
    return header+bytes(-len(header)%2048)+payload

def make_overlay(cache,dest):
    if dest.exists() or cache.resolve() in dest.resolve().parents:
        raise ValueError('Choose a NEW directory outside the cache')
    jobs=[('samp.img','luxe2.img'),('SAMPCOL.img','luxe2col.img')]
    src=ROOT/'files'
    for name,patch in jobs:
        original=cache/'texdb'/name
        if hashlib.sha256(original.read_bytes()).hexdigest()!=HASHES[name]:
            raise ValueError(f'{original} does not match release v1.0')
    dest.mkdir(parents=True)
    (dest/'texdb').mkdir()
    for name,patch in jobs:
        old=(cache/'texdb'/name).read_bytes()
        add=(src/'texdb'/patch).read_bytes()
        if patch=='luxe2.img':
            for file in ('luxe2city.img','luxe2veg.img'):
                add=merge(add,(src/'texdb'/file).read_bytes())
        combined=merge(old,add)
        index=list(entries(combined))
        assert len(index)==len(list(entries(old)))+len(list(entries(add)))
        (dest/'texdb'/name).write_bytes(combined)
    for d in ['SAMP','data']:
        shutil.copytree(src/d,dest/d)
    print('Overlay ready:',dest)


HASHES={'samp.img': '6f753696fcf81aa613c62dfc28f033846b0fbe91b4ee2c32564b69d06240a0ca', 'SAMPCOL.img': 'c1cb1d86cf32e3dfcca517b82340e1ba8cf63149fcacbb58f39c00ed082c0a6b'}
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('cache',type=Path,help='Original LuxeRussia v1.0 directory with texdb')
    ap.add_argument('dest',type=Path,help='Nonexistent output folder')
    args=ap.parse_args()
    make_overlay(args.cache,args.dest)
