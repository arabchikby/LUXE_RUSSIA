"""District planting, generated in world coordinates before clipping into streaming sectors."""
from collections import defaultdict
from math import sin,cos,pi,hypot
from random import Random
from shapely import Point,box,union_all,prepare

def grow(env):
    rng=Random(394151)
    rand,choose=rng.uniform,rng.choice
    blocks,counts,meshes,quad,tile,face=[env[k] for k in ('blocks','counts','meshes','quad','tile','face')]
    islands,road,walks,lawns,world,drive,centers=[env[k] for k in ('islands','road','walks','lawns','world','driveway','centers')]
    cx,cy=world(786,497)
    sx,sy=world(1134,481)
    # Keep stadium gates, shoulders, existing paved surfaces and all paths open.
    exclusion=[*env['planting_exclusions'],drive,*walks]
    exclusion.extend([p for p,c in lawns if c not in ('#465e56','#485e58','#4c575b','#505a58','url(#stone)')])
    exclusion.extend([box(sx-117,sy-96,sx+117,sy+96),box(sx-6,sy-337,sx+6,sy+337),
        box(sx-275,sy-6,sx+275,sy+6),box(cx-194,cy-196,cx+198,cy+196),
        box(1900,-2600,2900,-470),box(2220,600,2910,1420)])
    for a,b in [(1029,194),(692,731),(251,823),(1164,1176)]:
        x,y=world(a,b)
        exclusion.append(box(x-7,y-7,x+7,y+7))
    paved=union_all(exclusion)
    structures=union_all(blocks)
    # Prepare once. Point containment is much faster than a scan of all buildings per tree.
    grass=islands.buffer(-3,quad_segs=2).difference(road.buffer(4.3,quad_segs=3))
    grass=grass.difference(structures.buffer(4.6,quad_segs=2)).difference(paved.buffer(1.65,quad_segs=2))
    canopy=grass.buffer(-1.9,quad_segs=2)
    wild=canopy.difference(road.buffer(22,quad_segs=2)).difference(structures.buffer(19,quad_segs=2))
    for g in (grass,canopy,wild):prepare(g)
    cells=defaultdict(list)
    prototype=None
    def remember(x,y):
        cells[int(x//8),int(y//8)].append((x,y))
    def nearby(x,y,r):
        a,b=int(x//8),int(y//8)
        return any((x-u)**2+(y-v)**2<r*r for i in range(a-1,a+2) for j in range(b-1,b+2)
                   for u,v in cells.get((i,j),()))
    for x,y in env['avenue']:remember(x,y)
    def sheet(m,x,y,z,t,w,h,color):
        a,b=.5*w*cos(t),.5*w*sin(t)
        pts=[(x-a,y-b,z),(x+a,y+b,z),(x+a,y+b,z+h),(x-a,y-b,z+h)]
        quad(m,*pts,color)
        quad(m,*pts[::-1],color)
    def shrub(m,x,y,h,kind,flower=False,base=3.015,bed=False):
        if not bed and prototype is None and (not grass.contains(Point(x,y)) or nearby(x,y,.74)):return
        t=rand(0,pi)
        w=h*rand(1.1,1.59)
        for k in range(2):
            sheet(m,x,y,base,t+k*pi/2,w,h,kind)
        counts['shrubs']+=1
        if flower:
            # Anchor the blooms to leaf planes. Facets slope outward and downward from
            # a lighter centre so petals also read in profile at pedestrian height.
            c=choose(['df9654','b64468','ebd3ac','cb7492'])
            sheet(m,x,y,base,t+.74,w*.84,h*.87,'e2e6ac')
            for k in range(5):
                a=t+k*pi*.5
                z=base+h*rand(.55,.78)
                r=rand(.031,.059)
                if k==4:continue
                u,v=x+cos(a)*w*.196,y+sin(a)*w*.196
                ring=[(u+r*cos(a+j*pi*.4),v+r*sin(a+j*pi*.4),z+r*(j%2)*.26) for j in range(5)]
                for j in range(5):
                    face(m,[ring[j-1],ring[j],(u,v,z+.73*r)],c if j%2 else env['rgb'](c,1.14))
                face(m,[(u-.014,v,z),(u+.014,v,z),(u,v,base+h*.35)],'436636')
            counts['flowering_shrubs']+=1
    detail=Random(4812)
    def blades(m,x,y,height):
        # Small fans of blades in world space, darker at the roots. No collision.
        for j in range(4):
            t=j*2.4+detail.uniform(-.46,.46)
            dx,dy=cos(t),sin(t)
            a,b=x+.11*dx,y+.11*dy
            r=detail.uniform(.022,.056)
            h=height*detail.uniform(.66,1.16)
            c=detail.choice(['699142','8caa50','bfd073','637d40'])
            v=[(a-dy*r,b+dx*r,3.007),(a+dy*r,b-dx*r,3.007),
               (a+.47*h*dx,b+.47*h*dy,3.02+h)]
            face(m,v,c)
            face(m,v[::-1],c)
        counts['blade_clusters']+=1
    def meadow(m,x,y):
        if prototype is None and not grass.contains(Point(x,y)):return
        for k in range(2):
            sheet(m,x,y,3.02,rand(0,pi),rand(1.9,3.4),rand(.86,1.75),choose(['a9d578','c8d78a']))
        counts['grass_tufts']+=1
        for i in range(2 if prototype is not None else 4):
            blades(m,x+detail.uniform(-.91,.91),y+detail.uniform(-.59,.59),detail.uniform(.21,.49))
    def plant(x,y,species,height,spacing=5,formal=False):
        if prototype is None:
            if not formal and not canopy.contains(Point(x,y)):return
            if nearby(x,y,spacing):return
            remember(x,y)
            m=meshes['garden',*tile(x,y)]
        else:
            m=prototype
        h=height
        phase=rand(0,pi*2)
        # Trunks alone are solid. Keep the foot of each alpha cutout above the terrain.
        pine=species=='spruce'
        bark=None if pine else ('d2d4bc' if species=='birch' else '72563b')
        sides=3 if pine else 4
        radius=min(.37,max(.115,h*.022))
        for j in range(sides):
            def end(k,z,r):
                t=phase+k*2*pi/sides
                return x+r*cos(t),y+r*sin(t),3+z*h
            quad(m,end(j,0,radius),end(j+1,0,radius),end(j+1,.65,radius*.45),end(j,.65,radius*.45),bark,0)
        if pine:
            c=choose(['83c18b','6bac97','8fb46b'])
            for j in range(3):
                sheet(m,x,y,3.01,phase+j*pi/3,h*.57,h,c)
        else:
            birch=species=='birch'
            w=h*rand(.48,.62) if birch else h*rand(.69,.90)
            for j in range(2):
                sheet(m,x,y,3+h*.16,phase+j*pi/2,w*.94,h*.72,'b3cc89' if birch else '9fbe92')
            # Offset lower masses around the trunk. A smaller high crown breaks the flat skyline.
            shade=choose(['bbd58c','c8d99f']) if birch else choose(['95b66d','758e5a','bbd58c'])
            for j in range(3):
                a=phase+2*pi*j/3
                sheet(m,x+w*.185*cos(a),y+w*.185*sin(a),3+h*rand(.28,.39),
                      a+pi/2,w*.73,h*rand(.45,.57),shade)
            for j in range(2):
                sheet(m,x,y,3+h*.48,phase+j*pi/2,w*.71,h*.54,shade)
        counts['trees']+=1
        counts[species]+=1
        return m

    # Frame the paving with pairs of lindens. Avoid the event area, benches and light fittings.
    for axis in (0,1):
        for side in (-1,1):
            for j in range(-9,10):
                if abs(j)<2:continue
                u,v=j*16,side*159
                x,y=(cx+u,cy+v) if not axis else (cx+v,cy+u)
                if road.distance(Point(x,y))<10:continue
                m=plant(x,y,'linden',rand(10,15),7,True)
                if not m:continue
                counts['square_trees']+=1
                # Stone lip, planting soil and staggered perennial borders. Keep a 9 m gap.
                outer=3.38
                for k in range(16):
                    def ring(i,r,h):
                        t=i*pi/8
                        return x+r*cos(t),y+r*sin(t),3+h
                    quad(m,ring(k,outer,0),ring(k+1,outer,0),ring(k+1,outer,.38),
                         ring(k,outer,.38),'808388',0)
                    quad(m,ring(k,outer,.38),ring(k+1,outer,.38),ring(k+1,outer-.32,.38),
                         ring(k,outer-.32,.38),'c4bca1',0)
                    face(m,[ring(k,outer-.32,.38),ring(k+1,outer-.32,.38),(x,y,3.38)],'66804c',0)
                for k in range(14):
                    a=k*pi/7
                    shrub(m,x+2.3*cos(a),y+2.3*sin(a),.92+.15*sin(a*5),
                          '9bc384' if k%2 else '86ad6d',k%2==0,3.39,True)
                for k in range(6):
                    a=k*pi/3
                    shrub(m,x+cos(a),y+sin(a),1.45,'719c62',False,3.39,True)

    # Pairs of flowering bushes flank the gate. Fruit trees sit further down the path.
    for e in env['entrances']:
        if e['kind'] not in ('villa','club','cottage'):continue
        x,y=e['door'][:2]
        a,b=e['outside_center'][:2]
        h=hypot(x-a,y-b)
        dx,dy=(x-a)/h,(y-b)/h
        villa=e['kind']=='villa'
        for s in (-1,1):
            for j in range(6 if villa else 3):
                t=rand(6,9)+j*(15 if villa else 13)
                width=s*(rand(10,13) if villa else rand(7,9))
                u,v=x+dx*t-dy*width,y+dy*t+dx*width
                m=plant(u,v,'birch' if j%2 else 'linden',rand(7,11) if villa else rand(5,8))
                if m:
                    for k in range(6 if j==0 else 3):
                        off=s*(4+k*1.43)
                        shrub(m,x+dx*(t-2)-dy*off,y+dy*(t-2)+dx*off,rand(.83,1.45),'86ad6d',True)
                    meadow(m,u+1.4,v+1.2)
    # Trees specified in the map artwork, then regular street and courtyard planting.
    for p in env['trees']:plant(p.x,p.y,choose(['birch','linden']),rand(6.8,11),4.5)
    for line,width in centers:
        if width<8:continue
        kind=choose(['linden','birch','linden'])
        for k in range(26,int(line.length)-20,19):
            a,b=line.interpolate(k-1),line.interpolate(k+1)
            dx,dy=(b.x-a.x)*.5,(b.y-a.y)*.5
            if hypot(dx,dy)<.985:continue
            for s in (-1,1):
                off=s*(width*.5+9.2)
                u,v=(a.x+b.x)*.5-dy*off,(a.y+b.y)*.5+dx*off
                m=plant(u,v,kind,rand(8,12.7),7)
                if not m:continue
                counts['street_trees']+=1
                if rng.random()<.73:
                    for j in (-1,1):
                        t=rand(1.63,2.3)*j
                        shrub(m,u+t*dx,v+t*dy,rand(.86,1.5),choose(['86ad6d','9bc384','a1c067']),k%3==0)
                if rng.random()<.46:meadow(m,u-dy*s*1.6,v+dx*s*1.6)
    for g in blocks:
        a,b,c,d=g.bounds
        for i in range(6):
            x=choose([a-8,c+8])+rand(-3,3)
            y=rand(b-8,d+8)
            m=plant(x,y,choose(['birch','spruce','linden']),rand(6,12),6)
            if m:
                for j in range(3):
                    shrub(m,x+rand(-2,2),y+rand(-2,2),rand(1,1.9),'719c62' if j==0 else '9bc384')
    # A second staggered row suits wide setbacks. Preserve intersections and views around stops.
    for line,width in centers:
        if width<10:continue
        for k in range(18,int(line.length)-14,16):
            a,b=line.interpolate(k-1),line.interpolate(k+1)
            dx,dy=(b.x-a.x)*.5,(b.y-a.y)*.5
            for s in [-1,1]:
                off=s*(width*.5+rand(13.5,17.7))
                u,v=(a.x+b.x)*.5-dy*off,(a.y+b.y)*.5+dx*off
                if not (-1050<u<1800 and 350<v<2380):continue
                m=plant(u,v,choose(['birch','linden']),rand(8,13.5),6)
                if m:
                    counts['street_trees']+=1
                    for i in range(-2,3):
                        t=1.45*i+rand(-.3,.3)
                        shrub(m,u+dx*t+dy*s*1.9,v+dy*t-dx*s*1.9,rand(1,1.67),'86ad6d',k%5==0)
    # Strips of wildflowers and low shrubs outside the front lawns, away from walkways.
    garden_rng=Random(883)
    for e in env['entrances']:
        if e['kind'] not in ('villa','club','cottage'):continue
        x,y=e['door'][:2]
        a,b=e['outside_center'][:2]
        h=hypot(x-a,y-b)
        dx,dy=(x-a)/h,(y-b)/h
        villa=e['kind']=='villa'
        for s in (-1,1):
            for j in range(30 if villa else 16):
                t=3.9+j*1.42
                if j%9>6:continue
                width=s*(garden_rng.uniform(3.2,4.2)+.52*sin(t*.5))
                u,v=x+dx*t-dy*width,y+dy*t+dx*width
                key=('garden',*tile(u,v))
                if not meshes.get(key) or not grass.contains(Point(u,v)):continue
                m=meshes[key]
                shrub(m,u,v,rand(.72,1.25),'86ad6d' if j%3 else '719c62',j%3!=2)
                meadow(m,u-dy*s,v+dx*s)
    # Keep verges patchy, and keep the paving and civic forecourts open.
    for line,width in centers:
        if width<9:continue
        for dist in range(11,int(line.length)-8,12):
            a,b=line.interpolate(dist),line.interpolate(dist+1)
            side=detail.choice([-1,1])
            offset=(width*.5+detail.uniform(4.55,6.6))*side
            x,y=a.x-(b.y-a.y)*offset,a.y+(b.x-a.x)*offset
            key=('garden',*tile(x,y))
            if not meshes.get(key) or not grass.contains(Point(x,y)):continue
            for j in range(4):
                f=detail.uniform(-1.2,1.2)
                u,v=x+(b.x-a.x)*f,y+(b.y-a.y)*f
                if grass.contains(Point(u,v)):blades(meshes[key],u,v,detail.uniform(.18,.4))
    # Shared woodland clumps. All positions are checked against the complete footprint
    # before emitting the reusable model, so collisions and art see the same clearings.
    rng.seed(2896)
    from collections import Counter
    from shapely import contains_xy
    placements=env['placements']
    templates=[]
    real_counts=counts
    for variant in range(24):
        counts=Counter()
        prototype=[]
        trunks=[]
        for j in range(11):
            for attempt in range(30):
                t=rand(0,2*pi)
                r=rand(0,13.5) if j else 0
                u,v=round(cos(t)*r,3),round(sin(t)*r,3)
                if all(hypot(u-x,v-y)>4.8 for x,y in trunks):break
            else:continue
            trunks.append((u,v))
            species='spruce' if rng.random()<(0.77 if variant%2 else .18) else choose(['birch','linden'])
            plant(u,v,species,rand(8,18) if species=='spruce' else rand(6.5,14))
            for k in range(2):
                angle=t+k*pi
                shrub(prototype,u+2*cos(angle),v+2*sin(angle),rand(1,2.45),choose(['86ad6d','9bc384','a1c067']))
            if j%2==0:meadow(prototype,u-1.25,v+1.4)
        key=('wood',variant,0)
        templates.append((key,prototype,trunks,counts))
    counts=real_counts
    prototype=None
    # Jittered grid plus rejection keeps a mix of open meadows and wooded yards.
    for ix in range(-85,86):
        for iy in range(-80,77):
            x,y=round(ix*34+rand(-10,10),3),round(iy*34+rand(-10,10),3)
            if not contains_xy(wild,x,y):continue
            if rng.random()<(.15 if y>250 and x<1830 else .32):continue
            for key,m,trunks,totals in rng.sample(templates,3):
                if not all(contains_xy(canopy,x+u,y+v) and not nearby(x+u,y+v,4.9) for u,v in trunks):continue
                for u,v in trunks:remember(x+u,y+v)
                meshes[key]=m
                placements[key].append((x,y,3))
                counts.update(totals)
                counts['grove_trees']+=len(trunks)
                counts['groves']+=1
                break
    print('Landscape',counts,flush=True)
