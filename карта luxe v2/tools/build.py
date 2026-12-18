"""Rebuild the mobile world from the SVG plan. Metres, +Y north, quaternions identity."""
from plan import *
from streetfinish import enrich,container
from details import household,streetside
from properties import joinery,residential,commercial,connected,recreation,upholstery,salon_wall
from formats import archive, export
from collections import defaultdict,Counter
from shapely import constrained_delaunay_triangles as triangulate, set_precision, get_parts, STRtree
from shapely.ops import nearest_points
from math import sin,cos,pi,hypot
import random, json, shutil, hashlib, csv
rng=random.Random(7744)
BASE=3
T=208
assets=ROOT/'files'
maps=assets/'data/maps/TETRTALA'
out=assets/'texdb'
for d in (maps/'int',out,assets/'SAMP'):
    d.mkdir(exist_ok=True,parents=True)
meshes=defaultdict(list)
places=[]
blocks=[]
trim_batches=defaultdict(list)
entrances=[]
counts=Counter()

def tile(x,y):
    return math.floor(x/T),math.floor(y/T)

from materials import rgb
from district import exterior,decor,streetscape,finish_room,yard,villa_roof,plaza
from architecture import fittings,frontage,bake
interior_origins={}
room_types={}
property_info={}
room_light={}
placements=defaultdict(list)

def face(m,p,c,s=None):
    m.append((p,rgb(c) if c else None,s))

def quad(m,a,b,c,d,color,s=None):
    face(m,(a,b,c),color,s)
    face(m,(a,c,d),color,s)

def cube(m,x,y,z,w,d,h,c,solid=True):
    assert min(w,d,h)>0
    a,b=x-w/2,x+w/2
    u,v=y-d/2,y+d/2
    f=[(a,u,z),(b,u,z),(b,v,z),(a,v,z)]
    g=[(x,y,z+h) for x,y,z in f]
    s=0 if solid else None
    for i in range(4):
        quad(m,f[i-1],f[i],g[i],g[i-1],rgb(c,[.72,.94,.83,.66][i]) if c else None,s)
    quad(m,*g,c,s)
    if z>BASE+.12 and (solid or w*d>.28):
        quad(m,*reversed(f),rgb(c,.6) if c else None,s)

def turf(m,g,key):
    # Split only the visible ground. The underlying collision plane remains continuous.
    from shapely import box as boxes, intersection, get_parts, constrained_delaunay_triangles
    import numpy as np
    x,y=np.meshgrid(np.arange(13)*16+key[0]*T,np.arange(13)*16+key[1]*T)
    cuts=intersection(boxes(x,y,x+16,y+16).ravel(),g,grid_size=1/128)
    for p in get_parts(constrained_delaunay_triangles(cuts)):
        a,b,c=p.exterior.coords[:3]
        if (b[0]-a[0])*(c[1]-a[1])<(c[0]-a[0])*(b[1]-a[1]):b,c=c,b
        face(m,[(x,y,BASE) for x,y in (a,b,c)],'758658')

def surface(m,g,z,col,mat=None):
    if g.is_empty:return
    for p in triangulate(g).geoms:
        a,b,c=p.exterior.coords[:3]
        if (b[0]-a[0])*(c[1]-a[1])<(c[0]-a[0])*(b[1]-a[1]):
            b,c=c,b
        face(m,[(x,y,z) for x,y in (a,b,c)],col,mat)

def sites(g):
    x,y,u,v=g.bounds
    i,j=tile(x,y)
    a,b=tile(u,v)
    for r in range(i,a+1):
        for t in range(j,b+1):
            yield (r,t),box(r*T,t*T,(r+1)*T,(t+1)*T)

def layer(g,z,c):
    for key,cell in sites(g):
        p=cell.intersection(g)
        if p.area>.001:
            surface(meshes['land',*key],p,z,c)

# One seamless driveable plane. Only visual decals have offsets.
pavement=road.buffer(2.45,quad_segs=3).simplify(.10)
ground=set_precision(deck,1/128)
for key,cell in sites(ground):
    if not cell.intersects(ground):continue
    p=ground.intersection(cell)
    if p.area<.001:continue
    m=meshes['land',*key]
    # Cut pavements and tarmac out of the grass. Give the road a single
    # collision plane regardless of how many painted stripes cross the tile.
    asphalt=set_precision(cell.intersection(road),1/128)
    curb=set_precision(cell.intersection(pavement),1/128)
    if curb.area<.001:
        surface(m,p,BASE,None,0)
        turf(m,p,key)
    else:
        surface(m,p,BASE,None,0)
        turf(m,p.difference(curb),key)
        surface(m,curb.difference(asphalt),BASE,'aca99e')
        surface(m,asphalt,BASE,'494e55')
    coast=ground.boundary.intersection(cell)
    for line in get_parts(coast):
        pts=list(line.coords)
        for a,b in zip(pts,pts[1:]):
            quad(m,(*a,BASE),(*b,BASE),(*b,-4),(*a,-4),'796e5c',0)
            quad(m,(*b,BASE),(*a,BASE),(*a,-4),(*b,-4),'827766',0)

print('Land tiles',len(meshes),flush=True)
paint={'#547469':'498969','#577768':'428653','#596473':'62656a','url(#stone)':'b6b3a7','#bbae8e':'e4ce97','#897e67':'c2a575','#67899f':'4888a0','#626e7c':'8d9299'}
for p,c in lawns:
    layer(p.intersection(deck).difference(pavement),3.016,paint.get(c,'66804c'))
for g in walks:
    layer(g.difference(pavement),3.032,'c5bba3')
# One outline after union avoids stripes through junctions.
edges=road.buffer(-.32).boundary.buffer(.08,quad_segs=2).simplify(.04)
for key,cell in sites(road):
    if cell.intersects(road):
        layer(edges.intersection(cell),3.032,'e6e3ce')

for line,w in centers:
    if w<8:continue
    for t in range(4,int(line.length)-4,10):
        a,b=line.interpolate(t-1.65),line.interpolate(t+1.65)
        if a.distance(b)<3 or road.boundary.distance(a)>w*.52:continue
        layer(LineString([a,b]).buffer(.095,cap_style=2),3.032,'f6e9c2')
    from civic import SITES
    for t in range(24,int(line.length)-24,62):
        a=line.interpolate(t)
        b=line.interpolate(t+1)
        x,y=a.x-(b.y-a.y)*(w/2+1.25),a.y+(b.x-a.x)*(w/2+1.25)
        if any(hypot(x-a,y-b)<53 for _,_,a,b,*_ in SITES):continue
        if road.distance(Point(x,y))<.85 or not ground.contains(Point(x,y)):continue
        m=meshes['street',*tile(x,y)]
        cube(m,x,y,3,.19,.19,7.2,'4d5559')
        cube(m,x,y,3,.33,.33,.76,'363f49',False)
        tx,ty=(b.y-a.y)*1.3,-(b.x-a.x)*1.3
        cube(m,x+tx/2,y+ty/2,10.07,abs(tx)+.12,abs(ty)+.12,.1,'495464',False)
        cube(m,x+tx,y+ty,9.93,.82,.58,.15,'313940',False)
        cube(m,x+tx,y+ty,9.89,.72,.46,.045,'ffe2a0',False)
        # Footing, compression joint and illuminated side reflector.
        cube(m,x,y,3,.43,.43,.18,'808388',False)
        cube(m,x,y,3.64,.344,.344,.084,'acac9d',False)
        cube(m,x,y,9.83,.236,.236,.24,'333a3e',False)
        counts['lamps']+=1
# Barrier along each deck outside the coastline, open ends at both banks.
waterroad=road.difference(islands.buffer(-1))
for l in get_parts(road.buffer(1.95).boundary.difference(islands.buffer(2))):
    if l.length<3: continue
    for a,b in zip(l.coords,list(l.coords)[1:]):
        x,y=a
        m=meshes['land',*tile(x,y)]
        if math.dist(a,b)>125:
            seq=list(LineString([a,b]).segmentize(80).coords)
        else:seq=[a,b]
        for f,g in zip(seq,seq[1:]):
            m=meshes['land',*tile(*f)]
            for u,v in [(f,g),(g,f)]:
                quad(m,(*u,3),(*v,3),(*v,4.12),(*u,4.12),'939798',0)
# Flat pitch, banks of seats and four pedestrian entrances.
sx,sy=world(1134,481)
def pitch(x,y,w,h):
    layer(box(x-w/2,y-h/2,x+w/2,y+h/2),3.066,'498451')
    for g in [box(x-w/2+1,y-h/2+1,x+w/2-1,y+h/2-1).boundary, Point(x,y).buffer(h*.14).boundary,LineString([(x,y-h/2),(x,y+h/2)])]:
        layer(g.buffer(.17),3.09,'f8f8e8')
pitch(sx,sy,108,70)
for sign in [-1,1]:
    for k in range(7):
        for side in [-1,1]:
            for x,y,w,d in [(sx+side*33,sy+sign*(43+2*k),59,2),(sx+sign*(64+2*k),sy+side*21,2,35)]:
                cube(meshes['arena',*tile(x,y)],x,y,3,w,d,1+k*.78,['6a8eac','dedbd1','48698c'][k%3])
    cube(meshes['arena',*tile(sx,sy)],sx+sign*53,sy,5.42,.18,7.32,.17,'ebebe5',False)
places.append(('stadium',sx,sy,4))
for g,c in details:
    x,y=g.centroid.coords[0]
    m=meshes['street',*tile(x,y)]
    if c=='#547469':
        pitch(x,y,36,18)
        cube(m,x,y,3,.13,18,1,'ccccbc')
    if c=='#897e67':
        for j in (-4,4):
            cube(m,x+j,y,3,.26,.26,3.2,'bd6240')
        cube(m,x,y,6.19,8.3,.24,.23,'305a79')
        for j in (-2,2):
            cube(m,x+j,y,3.6,1.7,.6,.15,'f5bd40')
            for r in (-.76,.76):
                cube(m,x+j+r,y,3.72,.05,.05,2.5,'575959',False)
    if c=='#596473':
        a,b,u,v=g.bounds
        for i in range(int(a)+3,int(u),4):
            layer(box(i,b+1,i+.14,b+7).difference(road),3.09,'f8f8ea')


# Local +Y points into the house. Rotate the doorway towards the nearest road.
def rotate(mesh,x,y,q):
    co,si=[(1,0),(0,1),(-1,0),(0,-1)][q]
    def pos(u,v,z):
        return (x+co*u-si*v,y+si*u+co*v,z)
    return [([pos(*p) for p in tri],c,s) for tri,c,s in mesh],pos

def room(m,w,d,h,seed,role,cube):
    # A clear 3m central hall and offset doors lead into each side room.
    trim_color='493b32'
    oak=['624128','be8965','976635','7f5436'][seed%4]
    fabric=['397880','865353','657694','4d7452','ad713c'][seed%5]
    def piece(x,y,z,b,t,k,c,solid=True):
        cube(m,x,y,BASE+z,b,t,k,c,solid)
    finish={'showroom':'e0e0db','warehouse':'c4bca1','villa':'624128','club':'be8965'}.get(role,['deb98c','7f5436','e3b389'][seed%3])
    piece(0,0,0,w-.2,d-.2,.075,finish,False)
    if role not in ('showroom','warehouse'):piece(0,0,.076,2.35,d*.76,.018,'34353a',False)
    bounds=[]
    def furniture(x,y,b,t,k,c):
        assert abs(x)-b/2>1.4 and abs(x)+b/2<w/2-.18 and abs(y)+t/2<d/2-.18
        p=box(x-b/2,y-t/2,x+b/2,y+t/2)
        assert all(p.intersection(u).area<.001 for u in bounds)
        bounds.append(p)
        slim=(b,t) in [(1,2.3),(.55,.56),(1.3,2.4),(.78,1.4),(.49,.49),(.62,.65),(1.35,3)]
        if slim:
            # Continuous collision hull, open leg space in the visible geometry.
            piece(x,y,.08,b,t,k,None)
            chair=b<.7
            piece(x,y,k-.014,b,t,.094,c,False)
            for a in (-1,1):
                for v in (-1,1):
                    leg=.05 if chair else .079
                    piece(x+a*(b/2-.078),y+v*(t/2-.078),.08,leg,leg,k-.094,'302e2b',False)
            if b==1.35:piece(x,y,k+.079,b+.08,t+.09,.052,'624128',False)
        else:
            piece(x,y,.08,b,t,k,c)
    for sign in [-1,1]:
        # Vestibule, two openings per side, full-height partition.
        edge=w/2
        if role not in ('showroom','warehouse'):
            joinery(piece,sign,w,d,h,role,seed,oak)
        for side in [-1,1]:
            x=sign*(edge-1.3)
            y=side*d*.27
            mode=(seed%2+(sign>0))%2
            if role=='warehouse':
                for row in range(3):
                    furniture(sign*(4+row*3),y,1.4,d*.31,1.4+row*.46,oak)
            elif role=='showroom':
                furniture(x,y,1.3,3,1.04,'354256')
                piece(x,y,1.13,1.45,3.1,.1,'dce0e4')
                piece(sign*w*.23,y,.08,4.4,5.8,.04,'acb6bf',False)
            elif side>0 and mode==0:
                # Bed, headboard, pillows, bedside chest.
                furniture(x,y,1.85,2.25,.48,'e7ded4')
                piece(x,y-.35,.56,1.87,1.5,.12,fabric)
                piece(x,y+1,.56,1.88,.16,.74,oak)
                for k in [-.46,.46]:
                    piece(x+k,y+.67,.56,.71,.4,.13,'fcfaf2')
                furniture(x,y-1.65,.68,.58,.52,oak)
            elif side>0:
                furniture(x,y,1,3.25,.88,'a99b8d')
                piece(x,y,.96,1.06,3.3,.09,'e1e0d8')
                piece(x,y-.88,1.06,.7,.62,.03,'515c64')
                piece(x,y+.85,1.06,.7,.8,.03,'232834')
                piece(x,y,1.97,.64,3.21,.74,oak,False)
            elif mode==0:
                furniture(x,y,1,2.65,.45,fabric)
                piece(x+sign*.43,y,.52,.2,2.68,.55,fabric)
                for k in (-1.24,1.24):
                    piece(x,y+k,.52,1,.18,.31,fabric)
                upholstery(m,quad,x,y,sign,fabric)
                if role!="villa":salon_wall(cube,quad,m,w,d,h,sign,seed)
                furniture(x-sign*1.58,y,.78,1.4,.41,oak)
                piece(x-sign*1.58,y,.49,.85,1.5,.06,'caa887')
            else:
                furniture(x,y,1,2.3,.76,oak)
                piece(x,y,.84,1.07,2.38,.07,'d6b288')
                for k in [-.64,.64]:
                    furniture(x-sign*1.13,y+k,.55,.56,.44,fabric)
                    piece(x-sign*1.38,y+k,.52,.09,.56,.5,oak)
            # Interior side of the windows, inset frames and a sill.
            if role not in ('warehouse','showroom'):
                piece(sign*(edge-.26),y,1.15,.035,2.24,1.46,'7396a5',False)
                piece(sign*(edge-.31),y,1.09,.16,2.5,.09,'f1e4ce',False)
                piece(sign*(edge-.3),y,1.15,.05,.06,1.46,'eee9df',False)
                # Built-in storage along the rear wall of each room.
                if edge>6:
                    furniture(sign*3.55,side*(d/2-.77),2.6,.82,2.12,oak)
                    for j in range(3):
                        piece(sign*(2.69+j*.85),side*(d/2-1.2),.21,.79,.046,1.88,'c7aa87',False)
                if role=='villa':
                    # Secondary clusters around a rug, island, desk and library.
                    cx=sign*(edge*.46+.89)
                    piece(cx,y,.085,6.2,4.7,.025,['b79070','7a7e76','577179'][seed%3],False)
                    if side<0 and mode==0:
                        furniture(cx,y,1.3,2.4,.42,oak)
                        for dz in (-1,1):
                            furniture(cx+dz*2,y,1.1,3,.46,fabric)
                            piece(cx+dz*2.47,y,.53,.14,3,.61,fabric)
                    elif side>0 and mode==1:
                        furniture(cx,y,1.55,3.7,.91,oak)
                        piece(cx,y,1,1.72,3.84,.09,'ddd6cd')
                        for j in (-1,0,1):
                            furniture(cx-sign*1.44,y+j,.49,.49,.65,trim_color)
                    else:
                        furniture(cx,y,1.35,3,.74,oak)
                        for j in (-1,1):
                            furniture(cx+1.2*j,y,.62,.65,.46,fabric)
                            piece(cx+1.46*j,y,.52,.08,.65,.55,oak)
                        if side>0:
                            piece(cx,y,.83,.25,1.1,.6,'29363a',False)
                    # En-suite with dogleg entry and washbasin.
                    if side>0 and w>=26 and mode==0:
                        piece(sign*4.65,1.85,0,.16,3.7,h,'d6ddd8')
                        piece(sign*4.13,3.7,0,1.15,.15,h,'d6ddd8')
                        furniture(sign*3.12,.72,1.55,.72,.78,'dde3e6')
                        piece(sign*3.12,.72,.87,1.04,.43,.04,'6e9daa',False)
                        piece(sign*3.12,.13,1.12,1.5,.05,1.06,'83a4b3',False)
            if role=='showroom':
                for k in (-1,1):
                    piece(sign*w*.23+k*1.8,y,0,.22,.27,3.65,'3a5272')
                piece(sign*w*.23,y,3.66,4.1,.35,.15,'edc660')

            if role in ('warehouse','showroom'):piece(sign*w*.24,y,h-.11,1.25,.44,.09,'fff0b4',False)
    for y in ([-d*.3,0,d*.3] if role in ('showroom','warehouse') else []):
        piece(0,y,h-.09,.46,1,.08,'fff2cd',False)

def house(x,y,w,d,kind,index,openhouse):
    qx,qy=nearest_points(Point(x,y),road)[1].coords[0]
    q=max(range(4),key=lambda k:[y-qy,qx-x,qy-y,x-qx][k])
    if q%2:w,d=d,w
    m=[]
    small=kind in ('villa','cottage','shed','club')
    levels=1 if small or kind in ('showroom','warehouse') else rng.choice([2,3,4,5,7,9])
    h=4.65 if kind in ('showroom','warehouse') else 3.55
    H=h*levels
    color=rng.choice(['cdaf89','d0c2b4','a25842','b28f72','b8bfb6','e1cead','b4c0c7','a28878','d9ae73','d9d4c5'])
    trim=rng.choice(['373e46','4c5961','804638','475a52','364d61'])
    if kind in ('club','cottage','villa'):
        color=['ad8051','cdaf89','647ba3','a25842','e3d6bf','ddab87'][len(blocks)%6]
    elif index%7==2:color='e3d6bf'
    elif index%9==1:color='ddab87'
    if kind=='warehouse':color=('758198' if index%2 else 'a14428')
    if kind in ('urban','office'):
        color=['bb5b39','d8cdb4','e3d6bf','849591',color,'a25842','ddab87'][index%7]
    if kind=='club' and index%2:color='e5d5b6'
    if kind=='warehouse' and index%2:color='79868e'
    cube(m,0,0,3,w,d,H,color)
    frontage(m,w,d,H,kind,index,cube,quad)
    exterior(cube,m,w,d,H,kind,index,openhouse,trim)
    yard(cube,m,w,d,kind,len(blocks))
    enrich(m,cube,quad,w,d,H,kind,index,len(blocks)+1)
    if openhouse:
        token=len(entrances)
        # One closed shell per address. The original interiors start at Z=1000.
        keyint=('int',token%12,token//12)
        ix,iy,iz=-2550+keyint[1]*122,-2510+keyint[2]*124,820
        style=token if kind=='villa' else index% (2 if kind=='warehouse' else 5)
        template=(kind,round(w,6),round(d,6),style)
        keyint=room_types.setdefault(template,keyint)
        placements[keyint].append((ix,iy,iz))
        interior_origins.setdefault(keyint,(ix,iy,iz))
        if keyint not in room_light:
            interior=meshes[keyint]
            cube(interior,0,0,2.7,w+.4,d+.4,.3,'b7b8ad')
            for sign in (-1,1):
                cube(interior,0,sign*(d/2-.1),3,w,.2,h,'e0dbcc')
                cube(interior,sign*(w/2-.1),0,3,.2,d-.4,h,'ece2d1')
            cube(interior,0,0,3+h,w+.2,d+.2,.24,'f5f2e7')
            exterior_index=index
            if kind in ('villa','club','cottage'):index=style
            envelopes=[]
            def inside_box(m,x,y,z,b,t,k,c,solid=True):
                # The packing office replaces one warehouse rack bay and its load.
                if kind=='warehouse' and (1 if index%2 else -1)*x>2.6 and y>1.03 and z<6.71 and abs(x)<w/2-.34:
                    return
                if kind not in ('warehouse','showroom'):
                    # Clear the art and base trim from the new dining room arch.
                    if abs(y)<.265 and x and connected(kind,index,1 if x>0 else -1) and 3.01<z<5.57 and abs(x)>1.88 and abs(x)<w*.4 and t<.19:
                        return
                cube(m,x,y,z,b,t,k,c,solid)
                if c and b*t*k>.031:envelopes.append((x-b/2,y-t/2,z,x+b/2,y+t/2,z+k))
            room(interior,w,d,h,index,kind,inside_box)
            decor(inside_box,interior,w,d,h,kind,index)
            finish_room(inside_box,interior,w,d,h,kind,index)
            fittings(interior,w,d,h,kind,index,inside_box,quad)
            household(inside_box,quad,interior,w,d,h,kind,index)
            if kind in ('warehouse','showroom'):commercial(cube,quad,interior,w,d,h,kind,index)
            else:residential(cube,quad,interior,w,d,h,kind,index)
            if kind=='villa':recreation(cube,quad,interior,w,d,h,index)
            from floorplans import cull_hidden
            cull_hidden(interior,envelopes)
            room_light[keyint]=bake(interior,w,d,h,kind,index)
            info=property_info[keyint]=dict(width=w,depth=d,variant=style)
            if kind=='warehouse':
                info['office']=[(1 if index%2 else -1)*(8.176 if w>28 else 7.128),round(d*.126,4)]
            elif kind=='showroom':
                info['cars']=[[side*w*.23,-d*.27] for side in (-1,1)]
            else:
                info['kitchen']=1 if index%2==0 else -1
                if connected(kind,index,info['kitchen']):
                    info['passage']=info['kitchen']*(4.024 if kind=='villa' else 3.551)
                if kind=='villa':info['feature']=('Бильярдная','Пианино','Библиотека','Домашний бар')[(index//2)%4]
            index=exterior_index

    if kind not in ('shed','villa','cottage','club'):
        cube(m,0,-d/2-.78,5.92,3.75,1.65,.19,trim,False)
    if openhouse:
        for sign in (-1,1):
            cube(m,sign*1.39,-d/2-.06,3,.2,.2,2.9,trim,False)
            cube(m,sign*(w/2-.17),-d/2-.04,3,.36,.19,h,trim,False)
        if kind in ('villa','cottage','club'):
            for sign in (-1,1):
                cube(m,sign*2.25,-d/2-1.8,3,.25,.25,2.88,trim)
            cube(m,0,-d/2-1.18,5.94,5.35,2.45,.24,trim,False)
    for i in range(levels):
        for side in (-1,1):
            for axis,span in enumerate([w,d]):
                n=max(1,int(span/4.3))
                for j in range(n):
                    u=span*((j+.5)/n-.5)
                    if not i and side==-1 and axis==0 and abs(u)<2.7:continue
                    v=(d if axis==0 else w)*.5+.03
                    z=4+i*h
                    tone=['425765','55707b','677f8b','ccb885'][rng.randrange(4)]
                    a=[(u-1.06,side*v,z),(u+1.06,side*v,z),(u+1.06,side*v,z+1.62),(u-1.06,side*v,z+1.62)]
                    if axis:a=[(b,t,k) for t,b,k in a]
                    if (side>0)!=bool(axis):a.reverse()
                    if not i and side==-1 and not axis and kind in ('office','urban') and w>=14 and index%3!=1:
                        continue
                    if not axis and side==-1 and (small or (index+j+i)%3==0):
                        # Shadowed window lintel, drip groove and paired side reveals.
                        for edge in (-1,1):
                            px=u+edge*1.06
                            quad(m,(px-.047,-v-.026,z),(px+.047,-v-.026,z),
                                 (px+.047,-v-.026,z+1.67),(px-.047,-v-.026,z+1.67),'b7b3a7')
                        quad(m,(u-1.13,-v-.086,z+1.61),(u+1.13,-v-.086,z+1.61),
                             (u+1.13,-v-.086,z+1.72),(u-1.13,-v-.086,z+1.72),'5e605c')
                    if i and (index+j)%4==1:tone='97b2ba'
                    if kind in ('office','urban') and (index+3*i+j+axis*7)%5==0:tone='314957'
                    if kind in ('villa','club','cottage') and (index+j)%3==2:tone='97b2ba'
                    quad(m,*a,tone)
                    if not axis and side==-1 and i>0:
                        quad(m,(u-1.17,-v-.19,z-.06),(u+1.17,-v-.19,z-.06),
                             (u+1.17,-v,z-.008),(u-1.17,-v,z-.008),'d7d9d6')
                        if index%2:
                            quad(m,(u-.038,-v-.041,z),(u+.038,-v-.041,z),
                                 (u+.038,-v-.041,z+1.62),(u-.038,-v-.041,z+1.62),'e0dacc')
                    if not axis and (small or not i):
                        # Thin details facing the street only. No collision behind the glazing.
                        def sash(left,right,low,high,off,tone):
                            pv=side*(v+off)
                            corners=[(left,pv,low),(right,pv,low),(right,pv,high),(left,pv,high)]
                            quad(m,*(corners if side<0 else corners[::-1]),tone)
                        sash(u-1.18,u+1.18,z-.14,z,.08,'e4dcca')
                        sash(u-.04,u+.04,z,z+1.62,.04,'dedbd2')
                        sash(u-1.06,u+1.06,z+1,z+1.09,.05,'dedbd2')
                    if (not axis and i and j%3==index%3 and side==-1 and
                            not (H>10 and kind in ('urban','office') and index%4 in (0,2) and
                                 abs(u-(w*.5-2.35)*(-1 if index%4==0 else 1))<3.35)):
                        bottom=3+i*h
                        cube(m,u,-v-.48,bottom,2.84,1.03,.16,'878789',False)
                        for r in range(5):
                            t=u-1.306+r*.65
                            quad(m,(t,-v-1.043,bottom+.16),(t+.049,-v-1.043,bottom+.16),
                                 (t+.049,-v-1.043,bottom+1.06),(t,-v-1.043,bottom+1.06),'d2d1c9')
                        # Contrasting recessed balcony panels.
                        for du in (-1,1):
                            a=u+du*1.36
                            panel=[(a,-v,bottom+.16),(a,-v-1,bottom+.16),
                                   (a,-v-1,bottom+1.04),(a,-v,bottom+1.04)]
                            quad(m,*(panel if du<0 else panel[::-1]),trim)
                        for z0,z1,shade in [(.16,.91,['648092','849591','475a60','d1cab7'][(index+i//3)%4]),(.91,1.06,trim)]:
                            quad(m,(u-1.36,-v-1,bottom+z0),(u+1.36,-v-1,bottom+z0),
                                 (u+1.36,-v-1,bottom+z1),(u-1.36,-v-1,bottom+z1),shade)
    z=3+H
    cube(m,0,0,z,w+.54,d+.54,.23,'474844' if index%2 else '636b75')
    z+=.23
    if kind=='villa':
        villa_roof(cube,quad,face,m,w,d,z,counts['villa'])
    elif small and (kind=='cottage' or index%3!=1):
        trim=['697482','824e43','56656b'][index%3]
        a=w/2+.4
        b=d/2+.4
        r=z+min(4,d*.23)
        quad(m,(-a,-b,z),(a,-b,z),(a,0,r),(-a,0,r),trim,0)
        quad(m,(-a,0,r),(a,0,r),(a,b,z),(-a,b,z),rgb(trim,1.28),0)
        for k in (-1,1):
            face(m,[(a*k,-b*k,z),(a*k,b*k,z),(a*k,0,r)],color,0)
    else:
        cube(m,w*.2,d*.2,z,w*.24,d*.24,.95,rgb(trim,1.22))
    mm,pos=rotate(m,x,y,q)
    key=('block',*tile(x,y))
    if len(meshes[key])+len(mm)>12300:
        # Dense lots share a second batch at the same origin.
        key=('annex',*tile(x,y))
    meshes[key].extend(mm)
    # Keep the original district batch assignments, model IDs and portal references stable.
    detail=[]
    streetside(cube,quad,detail,w,d,H,kind,len(blocks))
    trim_batches[key].extend(rotate(detail,x,y,q)[0])
    counts[kind]+=1
    if kind in ('urban','office') and w>=14 and index%3!=1:
        counts['shopfronts']+=1
    if openhouse:
        entrance=pos(0,-d/2-2,BASE+1)
        entrances.append(dict(kind=kind,door=entrance,outside_center=pos(0,0,BASE+1),inside=(ix,iy-d/2+2,iz+1.08),center=(ix,iy,iz+1.08),angle=(180-q*90)%360,key=keyint,exterior=key,property=property_info[keyint],rooms=4 if kind not in ('showroom','warehouse') else 1))
    blocks.append(box(x-(d if q%2 else w)/2,y-(w if q%2 else d)/2,x+(d if q%2 else w)/2,y+(w if q%2 else d)/2))

# Individual parcels rather than filling oversized schematic blocks with one building.
square=Point(world(786,497)).buffer(120)
for i,(plot,kind) in enumerate(plots):
    # The tiny centre symbol in the SVG is a landmark, not a buildable lot.
    if plot.intersects(square):
        assert kind=='urban'
        continue
    a,b,u,v=plot.bounds
    x,y=plot.centroid.coords[0]
    px,py=x/S+786,786-y/S
    if kind=='urban':
        if px>1230 and py>950:kind='warehouse'
        elif px<330 and 720<py<762:kind='showroom'
        elif px<390 and py>1100:kind='club'
    caps={'villa':(34,26),'cottage':(15,13),'shed':(7,6),'warehouse':(36,25),'showroom':(32,24),'club':(18,16)}
    cw,cd=caps.get(kind,(rng.randint(18,30),rng.randint(15,24)))
    cols,rows=(max(1,int((u-a)/48)),max(1,int((v-b)/47))) if kind in ('urban','office','warehouse') else (1,1)
    for j in range(cols):
        for k in range(rows):
            x=a+(u-a)*(j+.5)/cols
            y=b+(v-b)*(k+.5)/rows
            w=min(cw,(u-a)/cols*.88)
            d=min(cd,(v-b)/rows*.88)
            foot=box(x-w/2-3,y-d/2-3,x+w/2+3,y+d/2+3)
            if not islands.covers(foot) or pavement.intersects(foot) or any(p.intersects(foot) for p in blocks):
                counts['excluded']+=1
                continue
            inside=kind in ('villa','cottage','warehouse','club','showroom') and min(w,d)>=12
            house(x,y,w,d,kind,i+j+k,inside)

# Paved approaches, forecourts and planting. Stay within the island and stop at asphalt.
drives=[]
for footprint in blocks:
    p=footprint.buffer(2.75,join_style=2)
    layer(p.difference(footprint).difference(road),3.055,'ada696')
for e in entrances:
    a=Point(e['door'][:2])
    b=Point(e['outside_center'][:2])
    p=nearest_points(a,road)[1]
    dx,dy=a.x-b.x,a.y-b.y
    dist=hypot(dx,dy)
    start=(a.x-2*dx/dist,a.y-2*dy/dist)
    width=3.2 if e['kind'] in ('warehouse','showroom') else 1.6
    opts=[(start,(p.x,a.y),p.coords[0]),(start,(a.x,p.y),p.coords[0]),(start,a.coords[0],p.coords[0])]
    for pts in [opts[2],opts[0],opts[1]]:
        route=LineString(pts).buffer(width)
        if not islands.covers(route) or any(g.intersects(route) for g in blocks if not g.contains(b)):continue
        route=route.difference(road)
        layer(route,3.062,'c7bca6')
        drives.append(route)
        break
    else:
        # Search around neighbouring buildings instead of crossing their walls.
        import heapq
        step=3
        forbidden=union_all([g.buffer(1.24,join_style=2) for g in blocks if g.distance(a)<450])
        free=islands.intersection(a.buffer(415)).buffer(-1.25).difference(forbidden)
        origin=(a.x,a.y)
        queue=[(0,0,origin)]
        costs={origin:0}
        prev={}
        end=None
        while queue:
            _,cost,node=heapq.heappop(queue)
            if cost>costs[node]:continue
            if road.distance(Point(node))<1:
                end=node
                break
            for du,dv in [(step,0),(0,step),(-step,0),(0,-step)]:
                dst=node[0]+du,node[1]+dv
                if cost+step>=costs.get(dst,1e8):continue
                if not free.covers(LineString([node,dst])):continue
                costs[dst]=cost+step
                prev[dst]=node
                heapq.heappush(queue,(cost+step+road.distance(Point(dst)),cost+step,dst))
        if end:
            pts=[end]
            while pts[-1]!=origin:pts.append(prev[pts[-1]])
            route=LineString(pts+[start]).simplify(.02).buffer(1.15,quad_segs=2).difference(road)
            layer(route,3.062,'c7bca6')
            drives.append(route)
        else:print('No path',e['kind'],origin)
counts['paths']=len(drives)
driveway=union_all(drives)
# Stadium concourse, access paths and markings.
ring=Point(sx,sy).buffer(1,quad_segs=18)
outside=affinity.scale(ring,110,89,origin=(sx,sy))
inside=affinity.scale(ring,89,69,origin=(sx,sy))
layer(outside.difference(inside),3.052,'aeaaa3')
for j in range(4):
    stripe=affinity.scale(ring,91+j*1.5,71+j*1.5,origin=(sx,sy))
    layer(stripe.boundary.buffer(.1),3.075,'f1dfce')
for axis in [0,1]:
    for k in (-1,1):
        start=(sx,sy+k*55) if axis else (sx+k*79,sy)
        end=(sx,sy+k*332) if axis else (sx+k*270,sy)
        layer(LineString([start,end]).buffer(3.5).difference(road),3.06,'b1afa9')
for k in (-1,1):
    x=sx+k*53
    for y in (-3.66,3.66):
        cube(meshes['arena',*tile(x,sy)],x,sy+y,3,.17,.17,2.45,'eeeedf')
    layer(box(min(x,x-16*k),sy-20,max(x,x-16*k),sy+20).boundary.buffer(.16),3.09,'f0f1df')
    for s in (-1,1):
        x,y=sx+68*k,sy+s*52
        m=meshes['arena',*tile(x,y)]
        cube(m,x,y,3,.82,.82,22,'909ba2')
        cube(m,x,y,25,6,1.5,3,'364658')
        for i in range(4):
            cube(m,x+i*1.4-2.1,y-.83*s,25.4,1.15,.25,2.2,'fffed4',False)
# Central square pavers, perimeter seating. Keep the middle open for events.
px,py=world(786,497)
plaza(globals(),px,py)
for axis in (0,1):
    for i in range(-9,10):
        x,y=(px+i*18,py) if axis else (px,py+i*18)
        layer(box(x-(.14 if axis else 174),y-(174 if axis else .14),x+(.14 if axis else 174),y+(174 if axis else .14)),3.04,'988e84')
for sign in (-1,1):
    for i in [-135,-100,-65,65,100,135]:
        x,y=px+i,py+sign*144
        m=meshes['street',*tile(x,y)]
        cube(m,x,y,3,4,.8,.5,'865437')
        cube(m,x,y+.32*sign,3.5,4,.16,.62,'a76f40')
        counts['benches']+=1
# Berths, industrial container rows, port cranes.
for u,v in [(1491,1081),(1495,1214),(1380,1394),(1286,1384)]:
    x,y=world(u,v)
    m=meshes['street',*tile(x,y)]
    for k in (-1,1):
        for j in (-1,1):
            cube(m,x+k*5,y+j*5,3,1,1,13,'d49938')
        cube(m,x+k*5,y,16,1,12,1,'e8b24c')
    cube(m,x+5,y,17,24,1.4,1.4,'d69b39')
    cube(m,x-4,y,18.4,3.2,2.6,2,'67818c')
for u,v in [(1446,1278),(1457,1044),(1250,1150),(1347,1352)]:
    x,y=world(u,v)
    for i in range(5):
        for j in range(4):
            a,b=x+3.4*i,y+13*j
            g=box(a-1.5,b-6.3,a+1.5,b+6.3)
            if not islands.covers(g) or g.intersects(pavement) or g.intersects(driveway) or any(g.intersects(p) for p in blocks):continue
            if any(hypot(a-x,b-y)<53 for _,_,x,y,*_ in SITES):continue
            for k in range(1+(i+j)%3):
                cube(meshes['street',*tile(a,b)],a,b,3+2.6*k,2.5,12,2.6,['7c4841','376180','577065','c68843'][(i+j+k)%4])
                container(meshes['street',*tile(a,b)],quad,a,b,3+2.6*k)
                counts['containers']+=1


planting_exclusions=[]
avenue=streetscape(globals())
# streetscape also places the infill on established streets.
assert len(trim_batches)==sum(key[0] in ('block','annex') for key in meshes)
for key,trim in trim_batches.items():
    assert trim
    meshes[key].extend(trim)
trim_batches.clear()
counts['boulevard_trees']=len(avenue)

# Park furniture.
for x,y in [(1029,194),(692,731),(251,823),(1164,1176)]:
    x,y=world(x,y)
    m=meshes['garden',*tile(x,y)]
    cube(m,x,y,3,12,12,.55,'bdbeb4')
    cube(m,x,y,3.55,11,11,.04,'609ea8',False)
    cube(m,x,y,3.55,2,2,2,'c5c7c2')
for p in walks:
    if p.length<55:continue
    x,y=p.centroid.coords[0]
    if driveway.distance(Point(x,y))<2 or p.distance(Point(x,y))>5 or road.distance(Point(x,y))<5 or not islands.covers(Point(x,y).buffer(3)):continue
    m=meshes['garden',*tile(x,y)]
    cube(m,x,y,3,2.6,.56,.45,'9a6846')
    cube(m,x,y+.25,3.45,2.6,.1,.55,'905c3a')
    counts['benches']+=1
print('World',len(meshes),counts,len(entrances),flush=True)


# Keep bridge piers and railings clear of the road bed.
for line,w in centers:
    for t in range(20,int(line.length),42):
        p=line.interpolate(t)
        if p.distance(islands)>9:
            m=meshes['land',*tile(p.x,p.y)]
            cube(m,p.x,p.y,-7,3.2,3.2,9.8,'8d8e8c')
            counts['piers']+=1
from landscape import grow
grow(globals())

def build():
    master=(ROOT/'base/luxe.IDE').read_bytes().decode('cp1251').splitlines()
    names=[]
    groups=defaultdict(list)
    dffs={}
    city={}
    foliage={}
    cols=defaultdict(bytes)
    lookup={}
    totals=Counter()
    manifest=[]
    for n,(key,m) in enumerate(sorted(meshes.items()),5000):
        if not m:continue
        kind,i,j=key
        name='lx2_'+kind+str(n)
        origin=interior_origins.get(key,((i+.5)*T,(j+.5)*T,3))
        if key in placements:origin=placements[key][0]
        dff,col,tri,ncol=export(m,name,n,(0,0,3) if kind in ('int','wood') else origin,room_light.get(key))
        assert len(dff)<1024*1024 and col,(key,len(dff),len(col))
        target=foliage if kind in ('garden','wood') else city if kind in ('block','annex','org','int') else dffs
        target[name+'.dff']=dff
        if kind=='int':room_light.pop(key)
        group='lv2%02d%02d.col'%((i+16)//4,(j+16)//4)
        if kind=='int':group='lv2i%d%d.col'%(i//2,j//2)
        if kind=='wood':group='lv2woods.col'
        cols[group]+=col
        dist={'land':299,'org':299,'street':160,'arena':295,'wood':170,'garden':185,'block':295,'annex':295,'int':88}[kind]
        flags=8 if kind in ('garden','wood') else 0
        names.append(f'{n}, {name}, TIKIS, {dist}, {flags}')
        sector=8 if kind=='int' else min(7,max(1,1+int((3000-origin[1])*7/6000)))
        locations=placements.get(key,[origin])
        for x,y,z in locations:
            target=sector if kind!='wood' else min(7,max(1,1+int((3000-y)*7/6000)))
            groups[target].append(f'{n}, {name}, 0, {x}, {y}, {z}, 0, 0, 0, 1, -1')
        totals['instances']+=len(locations)
        totals['placed_triangles']+=tri*len(locations)
        totals['placed_collision']+=ncol*len(locations)
        manifest.append([name,n,sector,*origin,tri,ncol,group,len(dff)])
        lookup[key]=name
        totals['triangles']+=tri
        totals['collision_faces']+=ncol
    for idx,(x,y) in enumerate(avenue):
        sector=min(7,max(1,1+int((3000-y)*7/6000)))
        mid,model=[(12477,'EMPR_BIRCH10'),(12479,'EMPR_BIRCH20'),(12477,'EMPR_BIRCH10')][idx%3]
        groups[sector].append(f'{mid}, {model}, 0, {x:.3f}, {y:.3f}, 3, 0, 0, 0, 1, -1')
    assert len(cols)<90 and max(map(len,cols.values()))<1024*1024
    def write(p,lines):
        p.write_bytes(('\r\n'.join(lines)+'\r\n').encode('cp1251'))
    master[master.index('end'):master.index('end')]=names
    write(maps/'luxe.IDE',master)
    for file in (ROOT/'base/int').iterdir():shutil.copyfile(file,maps/'int'/file.name)
    for k in range(1,9):
        f=maps/f'luxe{k}.IPL' if k<=7 else maps/'int/V2.IPL'
        write(f,['inst',*groups[k],'end'])
    dat=(ROOT/'base/gta.dat').read_bytes().decode('utf8').strip().splitlines()
    dat.append(r'IPL DATA\MAPS\TETRTALA\int\V2.IPL')
    for sub in ['data','SAMP']:write(assets/sub/'gta.dat',dat)
    (out/'luxe2.img').write_bytes(archive(dffs))
    (out/'luxe2city.img').write_bytes(archive(city))
    (out/'luxe2veg.img').write_bytes(archive(foliage))
    (out/'luxe2col.img').write_bytes(archive(cols))
    for e in entrances:
        e['model']=lookup[e.pop('key')]
        e['exterior']=lookup[e['exterior']]
    report=dict(interior_models=len(room_types),counts=counts,models=len(names),archives=len(cols),**totals,peak_dff=max(map(len,[*dffs.values(),*city.values(),*foliage.values()])),peak_col=max(map(len,cols.values())),spawn=[0,1100,4.1],scale=S)
    for file,data in [('world',report),('doors',entrances)]:
        (ROOT/(file+'.json')).write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    with (ROOT/'models.csv').open('w',newline='') as f:
        csv.writer(f).writerows([['name','id','sector','x','y','z','faces','col_faces','collision','dff_bytes'],*manifest])
    from portals import generate
    generate(ROOT,entrances)
    print(report)
if __name__=='__main__':build()
