"""Decode the top DXT mip of used v1.0 gta3 entries for the offline renderer."""
import io
import struct
import sys
from pathlib import Path
from PIL import Image

def decode(fp, off):
    fp.seek(off)
    tag,w,h,size,marker=struct.unpack('<IHHII',fp.read(16))
    w,h=w&4095,h&4095
    kind=tag>>16
    assert kind in {0x83f0,0x83f1,0x83f3}
    block=16 if kind==0x83f3 else 8
    data=fp.read(size-4)
    need=w*h*block//16
    raw=bytearray()
    index=0
    while len(raw)<need:
        copies=1
        if marker and data[index]==marker:
            copies=data[index+1]
            index+=2
        assert index+block<=len(data)
        raw+=data[index:index+block]*copies
        index+=block
    encoding=b'DXT5' if block==16 else b'DXT1'
    header=b'DDS '+struct.pack('<7I44x2I4s20x5I',124,0x81007,h,w,need,0,1,32,4,encoding,4096,0,0,0,0)
    return Image.open(io.BytesIO(header+raw[:need])).convert('RGBA')

def extract(directory, dest, names):
    labels=(directory/'gta3.txt').read_bytes().decode('latin1').splitlines()
    toc=(directory/'gta3.dxt.toc').read_bytes()
    dest.mkdir(exist_ok=True,parents=True)
    found=set()
    with (directory/'gta3.dxt.dat').open('rb') as fp:
        for i,row in enumerate(labels):
            if not row.startswith('"'): continue
            name=row.split('"')[1]
            if name not in names or name in found:continue
            offset=struct.unpack_from('<I',toc,4*i)[0]
            if offset==0xffffffff:continue
            decode(fp,offset).save(dest/(name+'.png'))
            found.add(name)
    if names-found:raise RuntimeError(names-found)
if __name__=='__main__':
    from materials import TABLE
    extract(Path(sys.argv[1]),Path('swatches'),{x[0] for x in TABLE.values()})
