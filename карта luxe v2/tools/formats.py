"""RenderWare 3.6, COL3 and sector aligned VER2 streams, little endian."""
from struct import pack
import math
from materials import uv_material
from pathlib import Path

def rw(tag, payload=b''):
    return pack('<III', tag, len(payload), 0x1803ffff) + payload

def nums(*args):
    return pack('<'+'I'*len(args), *args)

def floats(*args):
    return pack('<'+'f'*len(args), *args)

def export(mesh, name, model_id, origin, prelight=None):
    vertices, faces, cv, cf = {}, [], {}, []
    materials={}
    for tri, rgb, surface in mesh:
        local = [tuple(round((x-y)*128) for x,y in zip(p,origin)) for p in tri]
        a,b,c = local
        u,v = [[r-s for r,s in zip(p,a)] for p in [b,c]]
        if not any(u[i]*v[i-1] != u[i-1]*v[i] for i in range(3)):
            continue
        if rgb:
            texture,color,uvs=uv_material(tri,rgb)
            idx=materials.setdefault(texture,len(materials))
            # Per-vertex contact shading for prelit mobile geometry. Shared ground
            # tiles use identical colour on both sides of sector boundaries.
            indices=[]
            for p,uv in zip(local,uvs):
                value=color
                if prelight:
                    value=prelight(p,color,getattr(rgb,'key',''))
                elif texture in ('sw_grass01','grass_tile','Grass_128HV'):
                    x,y=p[0]/128+origin[0],p[1]/128+origin[1]
                    wave=.13*math.sin(.075*x+.11*y)+.092*math.sin(.18*y-.043*x)+.08*math.cos(.15*x-.08*y)
                    dry=.5+.5*math.sin(.061*x+math.cos(y*.124))
                    value=tuple(max(25,min(255,round(ch*f))) for ch,f in zip(color,
                        (.76+wave+.116*dry,1.00+wave,.99+wave*.72-.12*dry)))
                elif getattr(rgb,'key','') in ('699142','8caa50','bfd073','637d40'):
                    value=tuple(min(255,round(ch*(.51 if p[2]<6 else 1.13))) for ch in color)
                elif name.startswith('lx2_org') and p[2]<155:
                    value=tuple(round(ch*(.75+.25*max(p[2],0)/155)) for ch in color)
                elif name.startswith(('lx2_block','lx2_annex')):
                    # A shared grade across streamed shells. Recessed glazing has
                    # deeper shading at the head, siding is darker at the plinth.
                    h=max(0,p[2]/128)
                    light=.64+.36*min(h/1.57,1)
                    if texture in ('okno_1','okno_2'):
                        light*=.83+.23*uv[1]
                    elif texture in ('brick_white','bricks','wall_bricks02','garplaster','wall_white','mc_tf_panelwall2'):
                        light*=.95+.042*math.sin((p[0]+p[1])*.0016)
                    value=tuple(min(255,round(ch*light)) for ch in color)
                elif name.startswith('lx2_street') and p[2]<130:
                    value=tuple(round(ch*(.71+.29*max(0,p[2])/130)) for ch in color)
                indices.append(vertices.setdefault((p,value,uv),len(vertices)))
            faces.append((*indices,idx))
        if surface is not None:
            i,j,k = [cv.setdefault(p,len(cv)) for p in local]
            cf.append(pack('<HHHBB',i,k,j,surface,0x98))
    assert 0<len(vertices)<65535 and len(cv)<65535 and len(cf)<65535
    xyz = [tuple(x/128 for x in p) for p,rgb,uv in vertices]
    lo,hi = [tuple(f(a) for a in zip(*xyz)) for f in (min,max)]
    center = [(a+b)/2 for a,b in zip(lo,hi)]
    radius = math.dist(lo,hi)/2+.02
    sphere = floats(*center,radius)
    ext = rw(3)
    frame = rw(14,rw(1,nums(1)+floats(1,0,0,0,1,0,0,0,1,0,0,0)+nums(0xffffffff,0))+rw(3,rw(0x253f2fe,name.encode())))
    def string(x):
        b=x.encode()+bytes(1)
        return rw(2,b+bytes(-len(b)%4))
    def material(tex):
        texture=rw(6,rw(1,nums(0x1106))+string(tex)+string('')+ext) if tex else b''
        return rw(7,rw(1,nums(0,0xffffffff,0,int(bool(tex)))+floats(1,0,1))+texture+ext)
    matlist=rw(8,rw(1,nums(len(materials),*([0xffffffff]*len(materials))))+b''.join(material(t) for t in materials))
    colours=b''.join(bytes((*rgb,255)) for p,rgb,uv in vertices)
    uvdata=b''.join(floats(*uv) for p,rgb,uv in vertices)
    triangles=b''.join(pack('<4H',b,a,mid,c) for a,b,c,mid in faces)
    geom=nums(0x1004e,len(faces),len(vertices),1)+colours+uvdata+triangles+sphere+nums(1,0)+b''.join(floats(*p) for p in xyz)
    splits=[bytearray() for t in materials]
    for a,b,c,mid in faces:splits[mid].extend(nums(a,b,c))
    binmesh=rw(0x50e,nums(0,len(splits),3*len(faces))+b''.join(nums(len(part)//4,i)+part for i,part in enumerate(splits)))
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
