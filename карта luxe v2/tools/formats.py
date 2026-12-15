"""RenderWare 3.6, COL3 and sector aligned VER2 streams, little endian."""
from struct import pack
import math
from pathlib import Path

def rw(tag, payload=b''):
    return pack('<III', tag, len(payload), 0x1803ffff) + payload

def nums(*args):
    return pack('<'+'I'*len(args), *args)

def floats(*args):
    return pack('<'+'f'*len(args), *args)

def export(mesh, name, model_id, origin):
    vertices, faces, cv, cf = {}, [], {}, []
    for tri, rgb, surface in mesh:
        local = [tuple(round((x-y)*128) for x,y in zip(p,origin)) for p in tri]
        a,b,c = local
        u,v = [[r-s for r,s in zip(p,a)] for p in [b,c]]
        if not any(u[i]*v[i-1] != u[i-1]*v[i] for i in range(3)):
            continue
        if rgb:
            faces.append(tuple(vertices.setdefault((p,rgb),len(vertices)) for p in local))
        if surface is not None:
            i,j,k = [cv.setdefault(p,len(cv)) for p in local]
            cf.append(pack('<HHHBB',i,k,j,surface,0x98))
    assert 0<len(vertices)<65535 and len(cv)<65535 and len(cf)<65535
    xyz = [tuple(x/128 for x in p) for p,rgb in vertices]
    lo,hi = [tuple(f(a) for a in zip(*xyz)) for f in (min,max)]
    center = [(a+b)/2 for a,b in zip(lo,hi)]
    radius = math.dist(lo,hi)/2+.02
    sphere = floats(*center,radius)
    ext = rw(3)
    frame = rw(14,rw(1,nums(1)+floats(1,0,0,0,1,0,0,0,1,0,0,0)+nums(0xffffffff,0))+rw(3,rw(0x253f2fe,name.encode())))
    mat = rw(7,rw(1,nums(0,0xffffffff,0,0)+floats(1,0,1))+ext)
    matlist = rw(8,rw(1,nums(1,0xffffffff))+mat)
    colours = b''.join(bytes((*rgb,255)) for p,rgb in vertices)
    triangles = b''.join(pack('<4H',b,a,0,c) for a,b,c in faces)
    geom = nums(0x4a,len(faces),len(vertices),1)+colours+triangles+sphere+nums(1,0)+b''.join(floats(*p) for p in xyz)
    n = 3*len(faces)
    binmesh = rw(0x50e,nums(0,1,n,n,0)+b''.join(nums(*f) for f in faces))
    geolist = rw(26,rw(1,nums(1))+rw(15,rw(1,geom)+matlist+rw(3,binmesh)))
    atomic = rw(20,rw(1,nums(0,0,5,0))+ext)
    dff = rw(16,rw(1,nums(1,0,0))+frame+geolist+atomic+ext)
    if not cf:
        return dff,b'',len(faces),0
    verts = b''.join(pack('<3h',*p) for p in cv)
    verts += bytes(-len(verts)%4)
    data = floats(*lo,*hi)+sphere+pack('<HHH2x10I',0,0,len(cf),2,0,0,0,116,116+len(verts),0,0,0,0)+verts+b''.join(cf)
    col = pack('<4sI22sH',b'COL3',24+len(data),name.encode(),model_id)+data
    return dff,col,len(faces),len(cf)

def archive(entries):
    pos = (8+32*len(entries)+2047)//2048
    header = bytearray(b'VER2'+nums(len(entries)))
    body = bytearray()
    for name,data in entries.items():
        size = (len(data)+2047)//2048
        assert len(name)<24 and size
        header.extend(pack('<IHH24s',pos,size,0,name.encode()))
        body.extend(data)
        body.extend(bytes(-len(data)%2048))
        pos += size
    return header+bytes(-len(header)%2048)+body
