"""Run on a pristine cache and a fresh output path, including archive payload verification."""
import sys
from pathlib import Path
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from install import make_overlay,entries,ROOT

def index(p):
    b=p.read_bytes()
    return [(name,flags,sha256(b[2048*off:2048*(off+size)]).digest()) for name,off,size,flags in entries(b)]

def run(cache,dest):
    make_overlay(cache,dest)
    for old,addon in [('samp.img','luxe2.img'),('SAMPCOL.img','luxe2col.img')]:
        a=index(cache/'texdb'/old)
        b=index(ROOT/'files/texdb'/addon)
        if addon=='luxe2.img':
            for file in ('luxe2city.img','luxe2veg.img'):
                b+=index(ROOT/'files/texdb'/file)
        full=index(dest/'texdb'/old)
        assert a+b==full
        print(old,len(a),'+',len(b),'=',len(full),'payloads OK')
    for path in (ROOT/'files').rglob('*'):
        if path.is_file() and path.suffix!='.img':
            assert path.read_bytes()==(dest/path.relative_to(ROOT/'files')).read_bytes()
    for path in (cache/'data/maps/TETRTALA/int').iterdir():
        assert path.read_bytes()==(dest/'data/maps/TETRTALA/int'/path.name).read_bytes()
    print('Original interiors byte-identical')

if __name__=='__main__':run(*map(Path,sys.argv[1:]))
