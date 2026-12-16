"""Building detail, a separate interior grid, and streetscape assemblies."""
from math import sin, cos, pi
from random import Random

def exterior(cube, m, w, d, height, role, seed, openhouse, tint):
    def part(x,y,z,b,t,h,c,hit=False):
        cube(m,x,y,z,b,t,h,c,hit)
    f=-d/2
    # Recessed-looking base, door frame, house number plate, threshold and door pull.
    for s in (-1,1):
        part(s*(w/4+.66),f-.05,3,w/2-1.32,.12,.6,'8d8e8c')
        part(s*(w/2+.045),0,3,.1,d,.56,'8d8e8c')
    part(0,f-.11,3,1.68,.17,2.52,'b07044')
    part(.59,f-.23,4.02,.08,.09,.25,'d8bc76')
    part(-1.27,f-.11,4.53,.49,.08,.32,'254267')
    part(-1.27,f-.16,4.66,.31,.04,.06,'f8edd9')
    if openhouse:
        part(0,f-.18,5.63,.48,.15,.12,'f9dd96')
    if role in ('cottage','villa','club'):
        for s in (-1,1):
            part(s*(w/2-.35),f-.17,3,.14,.14,height,'505a5f')
            part(0,s*(d/2+.34),3+height,w+.96,.18,.16,'444950')
        if role!='villa':part(w*.29,d*.14,height+3,.87,.85,min(d*.23,4)+.9,'985037',True)
        if role!='villa':part(w*.29,d*.14,height+3+min(d*.23,4)+.9,1.09,1.06,.18,'555657')
        for k in (-1,1):
            part(k*2.23,f-1.7,3,.44,.47,.55,'8d8e8c')
            part(k*3.3,f-.64,3,1.33,.57,.5,'876b50',True)
            part(k*3.3,f-.64,3.5,1.23,.51,.34,'496443')
            for j in range(5):
                part(k*3.3+j*.23-.46,f-.67,3.8,.13,.14,.12,'dd9560' if j%2 else 'e8cdba')
    elif role=='warehouse':
        for s in (-1,1):
            part(s*w*.235,f-.12,3,4.65,.21,3.81,'758198')
            for dx in (-2.52,2.52):
                part(s*w*.235+dx,f-.45,3,.2,.2,.95,'efbb3a',True)
        part(0,f-.3,6.95,w*.86,1.2,.18,'495d70')
    elif role!='shed':
        part(0,f-.16,6,w+.34,.42,.26,tint)
        for i in range(max(0,int(height//3.55)-1)):
            part(0,f-.06,6.42+i*3.55,w,.17,.13,'e0dfd4')
            if i%2==0:
                part(w*.4,f-.3,6.8+i*3.55,.82,.55,.56,'ede9dd')
        # The shopfront side faces the street in the local frame.
        if role in ('office','urban') and w>=14 and seed%3!=1:
            band=['306364','934932','365371','b07735'][seed%4]
            part(0,f-.25,5.65,w-.42,.55,.44,band)
            for side in (-1,1):
                mid=side*(w*.25+.65)
                span=w*.5-2.35
                part(mid,f-.26,3.34,span,.14,2.13,'26383d')
                for pane in (-1,1):
                    part(mid+pane*span*.245,f-.35,3.43,span*.46,.06,1.83,'677f8b')
                part(mid,f-.48,3.2,span+.24,.84,.21,'808388')
                part(mid,f-.88,5.64,span,1.5,.12,band)
                for j in range(4):
                    part(mid+span*((j+.5)/4-.5),f-1.63,5.48,span/8,.07,.26,'efe2c7')
                part(mid,f-1.74,3,span*.72,.64,.52,'808388',True)
                part(mid,f-1.74,3.51,span*.69,.61,.45,'4b6e46')
        # Rooftop lift housing, ducts and parapets.
        for s in (-1,1):
            part(0,s*(d/2-.06),height+3.22,w,.22,.45,'818686')
            part(s*(w/2-.08),0,height+3.22,.23,d,.45,'818686')
        part(-w*.3,0,height+3.25,1.2,2.6,.8,'747d82')
        if role=='showroom':
            part(0,f-.7,6.46,w,.33,.83,'293e51')
            part(0,f-.91,6.6,w,.12,.08,'f7cb70')

def decor(cube,m,w,d,h,kind,n):
    def p(x,y,z,b,t,k,c,hit=False):
        cube(m,x,y,3+z,b,t,k,c,hit)
    # Clear central route, skirting, fluted entrance panels, ceiling beams.
    p(0,-d/2+.15,.075,1.68,.08,2.55,'b07044')
    p(.59,-d/2+.23,1.16,.1,.1,.2,'cfab62')
    for s in (-1,1):
        p(s*(w/2-.29),0,.08,.09,d-.6,.15,'80553f')
        p(0,s*(d/2-.28),.08,w-.58,.09,.15,'80553f')
        p(s*1.48,0,h-.14,.18,d-.52,.13,'cbb899')
        p(s*1.47,0,h-.19,.09,d-.54,.04,'ffe6bc')
        if kind in ('showroom','warehouse'):
            # Reception and two offices along the rear wall.
            p(s*w*.27,d/2-1.2,.08,5,.83,1.06,'b49572',True)
            p(s*w*.27,d/2-1.2,1.14,5.1,.96,.1,'dddde0')
            p(s*w*.27,d/2-1.2,1.24,.9,.15,.55,'273745')
            if kind=='warehouse':
                for y in (-d*.27,d*.27):
                    for k in (-1,0,1):
                        p(s*7,y+k*2.1,1.98,1.25,1.76,1.2,'b28d60')
            continue
        # Art and mirror on opposite sides of the hallway.
        p(s*1.64,0,1.02,.06,1.75,1.32,'77583c')
        p(s*1.59,0,1.1,.04,1.55,1.13,'78a0aa' if s>0 else 'ab7760')
        p(s*1.57,0,1.13,.03,1.46,.41,'425960')
        for side in (-1,1):
            p(s*w*.265,side*.13,.08,w*.33,.07,.11,'80553f')
            p(s*w*.265,side*.12,1.23,1.95,.045,1.22,'473a35')
            p(s*w*.265,side*.154,1.3,1.78,.025,1.08,['b9915e','698c96','b4a38c'][(s+side+n)%3])
            p(s*w*.265,side*.17,1.33,1.74,.015,.32,'48595d')

        # Kitchen backsplash, articulated handles and splash of warm task lighting.
        if (n%2+(s>0))%2:
            for j in range(5):
                p(s*(w/2-1.64),d*.27+(j-2)*.62,1.99,.08,.58,.68,'b49572')
                p(s*(w/2-1.7),d*.27+(j-2)*.62,2.08,.045,.26,.035,'414952')
            p(s*(w/2-1.5),d*.27,1.93,.14,2.95,.035,'fce2ab')
        if kind=='villa':
            for j in range(4):
                p(s*(w*.31),d/2-.53,.2+j*.58,3.8,.46,.1,'80553f',True)
                for k in range(7):
                    p(s*w*.31-1.4+k*.43,d/2-.54,.3+j*.58,.37,.29,.24+.05*(k%4),['8d4444','446371','c8ae74','d4c9ad'][(k+j)%4])
    p(0,d/2-.52,.08,2.2,.55,.92,'a97c52',True)
    p(0,d/2-.52,1.02,2.3,.61,.08,'d8d3c1')
    p(0,d/2-.35,1.28,1.46,.08,1.2,'7396a5')


def streetscape(env):
    from shapely import box,Point,union_all,prepare
    cube,counts,blocks,meshes,tile,rotate,house,layer=[env[k] for k in ['cube','counts','blocks','meshes','tile','rotate','house','layer']]
    islands,roads,centers,drive,walks,lawns=[env[k] for k in ['islands','road','centers','driveway','walks','lawns']]
    rng=Random(2455)
    bank=env['world']
    limits=box(-1020,340,1790,2350)
    skip=union_all([drive,roads.buffer(6),*walks,*[g for g,c in lawns],Point(bank(1134,481)).buffer(345),Point(bank(786,497)).buffer(228),box(2140,540,2910,1440)])
    free=islands.intersection(limits).difference(skip)
    prepare(free)
    # Infill on both sides of established streets, with offsets for corner sightlines.
    start=len(blocks)
    for line,w in centers:
        if w<10:continue
        for t in range(45,int(line.length)-24,55):
            a,b=line.interpolate(t),line.interpolate(t+3)
            if max(abs(a.x-b.x),abs(a.y-b.y))<2.96:continue
            for side in (-1,1):
                if len(blocks)-start>=230: break
                x=round(a.x-side*(b.y-a.y)*11,2)
                y=round(a.y+side*(b.x-a.x)*11,2)
                width=rng.choice([16,20,24,26])
                depth=rng.choice([14,17,21])
                footprint=box(x-width/2,y-depth/2,x+width/2,y+depth/2)
                if not free.covers(footprint.buffer(4)):continue
                if any(g.distance(footprint)<13 for g in blocks):continue
                house(x,y,width,depth,'office' if t%3 else 'urban',len(blocks),False)
                layer(footprint.buffer(3.4,join_style=2).difference(footprint),3.055,'ada696')
                from shapely import LineString
                entrance_path=LineString([(x,y),a]).buffer(1.4).difference(roads)
                env['planting_exclusions'].append(entrance_path)
                layer(entrance_path,3.062,'c7bca6')
    counts['infill']=len(blocks)-start
    from civic import place
    sites=place(env)
    bi=union_all([*blocks,*sites]).buffer(2)
    planting_exclusions=env['planting_exclusions']
    # Side bays on wide, empty verges; reject sites where buildings, footpaths,
    # the waterfront or driveway access leave too little room to manoeuvre.
    restricted=union_all([bi,drive.buffer(2),*walks,*[p for p,c in lawns]])
    prepare(restricted)
    for line,w in centers:
        if line.length<120 or w<10:continue
        for t in range(105,int(line.length)-35,170):
            a,b=line.interpolate(t-10),line.interpolate(t+10)
            if max(abs(a.x-b.x),abs(a.y-b.y))<19.999:continue
            dx,dy=round((b.x-a.x)/20),round((b.y-a.y)/20)
            x,y=(a.x+b.x)/2-dy*(w/2+5.35),(a.y+b.y)/2+dx*(w/2+5.35)
            if not limits.covers(Point(x,y)):continue
            width,depth=(11,3) if dx else (3,11)
            parcel=box(x-width,y-depth,x+width,y+depth)
            if restricted.intersects(parcel) or not islands.covers(parcel) or roads.distance(parcel)<2.2:continue
            planting_exclusions.append(parcel)
            layer(parcel,3.044,'62656a')
            for i in range(-3,4):
                u,v=x+dx*i*2.92,y+dy*i*2.92
                du,dv=(.065,2.38) if dx else (2.38,.065)
                layer(box(u-du,v-dv,u+du,v+dv),3.07,'ede9db')
            counts['parking_spaces']+=6
    reserve=union_all([drive.buffer(1.5),bi,Point(bank(1134,481)).buffer(127)])
    prepare(reserve)
    green=[]
    for li,(line,w) in enumerate(centers):
        if w<10:continue
        for t in range(40,int(line.length)-20,31):
            a,b=line.interpolate(t),line.interpolate(t+1)
            dx,dy=b.x-a.x,b.y-a.y
            if max(abs(dx),abs(dy))<.998:continue
            for side in (-1,1):
                x,y=a.x-side*dy*(w*.5+6.4),a.y+side*dx*(w*.5+6.4)
                p=Point(x,y)
                if roads.distance(p)<5 or reserve.intersects(p) or not islands.contains(p.buffer(4)):continue
                q=max(range(4),key=lambda k:[side*dx,side*dy,-side*dx,-side*dy][k])
                m=[]
                def part(xx,yy,z,b,t,h,c,hit=True):
                    cube(m,xx,yy,3+z,b,t,h,c,hit)
                if t%341==40 and line.length>145 and side==1:
                    # Transit shelter, timetable, seating and waste bin.
                    part(0,0,0,7.8,3.5,.11,'8d8e8c')
                    for s in (-1,1):
                        part(3.2*s,.97,0,.14,.14,3.18,'334855')
                        part(3.2*s,-.92,0,.14,.14,3.18,'334855')
                        part(3.2*s,0,.7,.1,1.85,2.15,'7799a1')
                    part(0,1,.18,6.3,.12,2.79,'526974')
                    part(0,0,3.14,7.36,3.08,.22,'31536e')
                    part(0,-1.56,3.15,7.32,.07,.14,'e8b666',False)
                    part(0,.43,.13,4.1,.52,.43,'905c3a')
                    part(2.24,.88,1.23,1.08,.09,1.39,'e1dfcc',False)
                    for k in range(6):
                        part(2.24,.82,1.48+k*.16,.82-.06*k,.04,.05,'446483',False)
                    part(-3.77,-.7,0,.58,.58,.92,'44565c')
                    for s in (-1,1):
                        part(3.2*s,.04,1.27,.15,2.04,.13,'d5ac67',False)
                        for k in range(3):
                            part(s*(.59+k*.94),.85,1.35,.081,.19,1.62,'40505a',False)
                    part(0,-.56,3.08,5.91,.16,.064,'fff1cd',False)
                    part(0,.82,.69,4.06,.11,.28,'a97c52',False)
                    part(-3.77,-.7,.92,.62,.62,.12,'353b40',False)
                    planting_exclusions.append(p.buffer(4.5))
                    from streetfinish import digits
                    def panel(left,right,front,height,tone):
                        env['quad'](m,(left,front,height+3),(right,front,height+3),
                                    (right,front,height+3.104),(left,front,height+3.104),tone)
                    def marking(l,r,z,h,y,c):
                        env['quad'](m,(l,y,z+3),(r,y,z+3),(r,y,z+3+h),(l,y,z+3+h),c)
                    # Stop index and colour strip; numbering does not imply a bus route.
                    marking(-3,-1.88,1.91,.72,.867,'203956')
                    digits(str(counts['bus_stops']+1),-2.44,.842,2.04,.45,marking)
                    panel(-3,-1.88,.845,1.91,['4ea387','dcaf48','d15848'][li%3])
                    for x0 in (-1.63,0,1.63):
                        part(x0,.41,.56,.084,.49,.25,'383f42',False)
                    counts['bus_stops']+=1
                elif t%155==40 and side==-1:
                    part(0,0,0,.14,.14,3.12,'929897')
                    part(0,0,2.36,.12,.88,.83,'25466c',False)
                    for sign in (-1,1):
                        part(.069*sign,0,2.53,.04,.58,.47,'eee8c8',False)
                    planting_exclusions.append(p.buffer(1))
                    counts['signs']+=1
                else:
                    if rng.random()<.58:green.append((x,y))
                    if li%3!=2 and limits.covers(p):
                        for dist in (-4.2,4.2):
                            sx,sy=x+dx*dist,y+dy*dist
                            if reserve.intersects(Point(sx,sy).buffer(2)) or roads.distance(Point(sx,sy))<5:continue
                            if not islands.contains(Point(sx,sy).buffer(2)):continue
                            m=meshes['garden',*tile(sx,sy)]
                            cube(m,sx,sy,3,abs(dx)*2.4+.75,abs(dy)*2.4+.75,.32,'808388',True)
                            cube(m,sx,sy,3.31,abs(dx)*2.35+.65,abs(dy)*2.35+.65,.59,'486339',False)
                            planting_exclusions.append(Point(sx,sy).buffer(1.6))
                            counts['hedges']+=1
                    continue
                meshes['street',*tile(x,y)].extend(rotate(m,x,y,q)[0])
        # Zebra crossings near bends and intersections, away from the bridge deck.
        for t in range(82,int(line.length)-25,255):
            a,b=line.interpolate(t),line.interpolate(t+1)
            dx,dy=b.x-a.x,b.y-a.y
            if not islands.contains(a.buffer(w)) or roads.boundary.distance(a)>w*.52:continue
            from shapely import LineString
            for j in range(-int(w*.45),int(w*.45)+1):
                x,y=a.x-j*dy,a.y+j*dx
                stripe=LineString([(x-1.85*dx,y-1.85*dy),(x+1.85*dx,y+1.85*dy)]).buffer(.245,cap_style=2)
                layer(stripe.intersection(roads),3.047,'eee8d8')
            counts['crosswalks']+=1
    return green


def finish_room(cube,m,w,d,h,kind,n):
    """Concentrate fine detail inside independently streamed units."""
    if kind in ('warehouse','showroom'):return
    def p(x,y,z,b,t,k,c,hit=False):
        cube(m,x,y,3+z,b,t,k,c,hit)
    for sign in (-1,1):
        for side in (-1,1):
            x=sign*(w/2-.4)
            y=side*d*.27
            for end in [-1,1]:
                # Pleated window dressing and an upper rail.
                for i in range(4):
                    p(x-sign*(i%2)*.06,y+end*(1.17+i*.105),.23,.12,.115,2.72,'95827a' if i%2 else 'f4eade')
            p(x-sign*.09,y,2.94,.14,3.34,.07,'5c4940')
            # Wall trim and a warm strip below the crown moulding.
            p(sign*w*.28,side*.21,h-.16,w*.42,.18,.14,'ebded3')
            p(sign*(w/2-.32),side*d*.25,h-.16,.17,d*.46,.14,'ebded3')
            p(sign*w*.26,side*(d/2-.31),h-.16,w*.43,.17,.14,'ebded3')
            if kind=='villa':
                cx=sign*(w*.23+.89)
                if side<0 and (n%2+(sign>0))%2==0:
                    for arm in (-1,1):
                        for i in [-1,0,1]:
                            p(cx+arm*2,y+i,.55,.91,.94,.105,'95827a')
                            p(cx+arm*2.31,y+i,.69,.19,.79,.42,'f4eade' if i else 'ad713c')
                        for i in [-1,1]:
                            p(cx+arm*2,y+i*1.43,.52,1.1,.17,.42,'95827a')
                    p(cx,y,.53,1.43,2.55,.095,'f5ede1')
                    for i in range(3):
                        p(cx,y+.56,.63+.07*i,.35+i*.045,.55,.066,['324856','d4bd99','a46148'][i])
                    p(cx,y-.65,.63,.21,.21,.46,'78958b')
                elif side>0 and (n%2+(sign>0))%2:
                    # Extractor hood, island surface, hob and pendant trio.
                    p(cx,y,1.113,1,1.44,.037,'1d2629')
                    for j in (-1,0,1):
                        p(cx,y+j,2.46,.045,.045,1.05,'443b36')
                        from architecture import lathe
                        lathe(m,cx,y+j,5.19,[(.25,0),(.25,.054),(.06,.249),(.045,.29),(0,.29)],'714f35')
                        lathe(m,cx,y+j,5.19,[(0,-.034),(.24,0)],'ffe2a0')
                    p(sign*(w/2-1.8),y-.89,1.1,.055,.055,.41,'bcbabe')
                    p(sign*(w/2-1.63),y-.89,1.49,.39,.055,.055,'bcbabe')
                elif side<0:
                    for i in (-1,1):
                        for j in (-1,1):
                            p(cx+i*.41,y+j*.76,.86,.42,.44,.025,'f7f3ed')
                    p(cx,y,.86,.26,.26,.36,'a8805b')
                    p(cx,y,1.21,.42,.42,.33,'64815f')
                else:
                    p(cx,y,.83,.36,.8,.05,'25313a')
                    p(cx-.18,y,.94,.04,.91,.45,'54778c')
                    p(cx-.41,y,.86,.18,.68,.035,'303638')
                # Slatted accent panel on far wall, low console and a large screen.
                if side<0:
                    fy=-d/2+.32
                    for i in range(-9,10):
                        p(cx+i*.21,fy,.18,.13,.115,3,'744833')
                    p(cx,fy+.2,1.11,2.93,.16,1.62,'22262c')
                    p(cx,fy+.29,1.18,2.8,.04,1.48,'364552')
                    p(cx,fy+.44,.17,4.35,.64,.55,'80553f',True)
                    for i in (-1,0,1):
                        p(cx+i*1.38,fy+.78,.21,1.34,.05,.46,'d7c6af')
                # Potted plant in the unused corner.
                x=sign*(w/2-.95)
                y=side*(d/2-.94)
                p(x,y,.08,.57,.57,.62,'c69a72',True)
                for i in range(5):
                    p(x+.23*cos(i*1.26),y+.23*sin(i*1.26),.66,.2,.19,.65+.13*i,'47714b' if i%2 else '668856')
        for i in range(3):
            p(sign*1.54,(i-1)*d*.31,h-.46,.23,.36,.42,'c2a67f')
            p(sign*1.54,(i-1)*d*.31,h-.51,.19,.29,.06,'fff1b6')

def yard(cube, mesh, w, d, role, seed):
    if role not in ('villa','club','cottage'):return
    # Plot edge and planting stay on the house side of the facing street.
    fence='ad8051' if seed%2 else '647ba3'
    def part(x,y,z,a,b,c,t,hit=True):
        cube(mesh,x,y,z,a,b,c,t,hit)
    for side in (-1,1):
        front=-d/2-2.65
        extent=w/2+2.35
        part(side*extent,0,3,.17,d+5.3,1.15,fence)
        part(side*(extent+2.23)/2,front,3,extent-2.23,.18,1.05,fence)
        part(side*(extent+2.23)/2,front,4.05,extent-2.23,.25,.085,'555252',False)
        for i in range(5):
            part(side*extent,front+i*(d+5.3)/4,3,.32,.32,1.35,'808388')
        part(side*2.23,front,3,.42,.42,1.52,'808388')
        part(side*2.23,front,4.52,.3,.3,.32,'ffe8b0',False)
        if role=='villa':
            part(side*(extent-1),0,3,.88,d,1.25,'506847')
    part(0,d/2+2.5,3,w+4.7,.15,1.15,fence)


def villa_roof(cube,quad,face,m,w,d,z,variant):
    """Set-back wings, a walkable terrace and optional hipped roof."""
    def p(x,y,h,a,b,c,color,hit=False):
        cube(m,x,y,z+h,a,b,c,color,hit)
    style=variant%4
    wall=['e3d6bf','cdaf89','ddab87','d9d4c5'][style]
    dark=['36434c','5a4940','503939','303739'][style]
    stone=['b6b3a7','e3d6bf','b6b3a7','808388'][style]
    a,b=w*[.36,.45,.33,.41][style],d*.39
    center=[-w*.048,0,w*.065,0][style]
    front=-d/2
    # Residential upper volume with relief at both eaves.
    p(center,0,0,2*a,2*b,3.54,wall,True)
    p(center,0,3.54,2*a+.85,2*b+.85,.21,dark,True)
    p(center,0,3.75,2*a+.65,2*b+.65,.12,stone,True)
    p(0,0,-.21,w+.82,d+.82,.23,stone)
    for side in [-1,1]:
        for axis,t,v in [(0,a,b),(1,b,a)]:
            n=max(3,round(2*t/3.65))
            def panel(x,y,h,span,dep,height,c):
                if axis:p(center+y,x,h,dep,span,height,c)
                else:p(center+x,y,h,span,dep,height,c)
            for j in range(n):
                u=t*((2*j+1)/n-1)
                panel(u,side*(v+.045),.44,2.31,.12,2.64,dark)
                for k in [-1,1]:
                    panel(u+k*.54,side*(v+.121),.58,1.01,.045,2.31,'677f8b')
                panel(u,side*(v+.18),.39,2.55,.36,.12,stone)
                panel(u,side*(v+.19),2.46,2.26,.08,.08,stone)
                if style in (0,3) and axis==0 and j:
                    for k in range(3):
                        panel(u-t/n+(k-1)*.18,side*(v+.21),.02,.105,.39,3.51,'744833')
        # Rail posts and continuous safety rail. The front edge overlooks the entry.
        for axis,t,v in [(0,w/2,d/2),(1,d/2,w/2)]:
            count=round(t/1.25)
            for j in range(count+1):
                u=t*(2*j/count-1)
                x,y=(u,side*v) if not axis else (side*v,u)
                p(x,y,0,.10,.10,1.12,dark)
            for h in [.23,.62,1.05]:
                p(0 if not axis else side*v,side*v if not axis else 0,h,
                  2*t if not axis else .1,.1 if not axis else 2*t,.085,dark,h>1)
        # Portico with solid columns outside the player path.
        p(side*2.24,front-1.79,-3.78,.53,.54,3.7,stone,True)
        p(side*2.24,front-1.79,-.68,.76,.76,.24,dark)
        for dx in [-.42,0,.42]:
            p(side*(w/2-.65+dx),front-.12,-3.78,.23,.38,3.55,stone)
    p(0,front-1.06,-.48,6.28,2.95,.38,stone,True)
    p(0,front-2.55,-.38,6.32,.11,.17,dark)
    if style in (1,2):
        v=a+.62
        q=b+.62
        l=max(1,v*.53)
        base=[(center+x,y,z+3.87) for x,y in [(-v,-q),(v,-q),(v,q),(-v,q)]]
        left,right=(center-l,0,z+6.93),(center+l,0,z+6.93)
        roof='824e43' if style==2 else '56656b'
        quad(m,base[0],base[1],right,left,roof,0)
        quad(m,base[2],base[3],left,right,roof,0)
        face(m,[base[1],base[2],right],roof,0)
        face(m,[base[3],base[0],left],roof,0)
    else:
        p(center+a*.44,b*.4,3.87,2.2,1.5,1.12,stone,True)
        p(center+a*.44,b*.4,4.99,2.45,1.7,.15,dark)
        for s in [-1,1]:
            p(center,s*b,3.87,2*a,.19,.42,dark,True)
            p(center+s*a,0,3.87,.19,2*b,.42,dark,True)

def plaza(env,x,y):
    """Stone compass inlay, promenade lamps and stepped borders. No centre obstacle."""
    from shapely import Point,Polygon
    cube,layer,tile,meshes,counts,roads=[env[k] for k in ('cube','layer','tile','meshes','counts','road')]
    origin=Point(x,y)
    assert roads.distance(origin)>55
    for r,d,c in [(46,2,'7d756e'),(42,.55,'ded3bb'),(38,1.4,'91877d'),(13,2,'827766')]:
        layer(origin.buffer(r,quad_segs=24).difference(origin.buffer(r-d,quad_segs=24)),3.065,c)
    for j in range(16):
        a=j*pi/8
        def point(r,t):return (x+r*cos(t),y+r*sin(t))
        for side in (-1,1):
            layer(Polygon([point(14,a),point(36 if j%2==0 else 27,a),point(15,a+side*.17)]),3.067,
                  'e6d6b7' if side>0 else '837971')
    for axis in (0,1):
        for side in (-1,1):
            for t in (-123,-85,-48,48,85,123):
                u,v=(x+t,y+side*132) if not axis else (x+side*132,y+t)
                if roads.distance(Point(u,v))<12:continue
                m=meshes['street',*tile(u,v)]
                def part(dx,dy,z,w,d,h,c,solid=False):
                    if axis:dx,dy,w,d=dy,dx,d,w
                    cube(m,u+dx,v+dy,3+z,w,d,h,c,solid)
                part(0,0,0,13,3.25,.54,'808388',True)
                part(0,0,.54,12.7,2.94,.12,'e0dbcc')
                for s in (-1,1):
                    part(s*3.55,0,.66,5.37,2.53,.66,'466040')
                    for k in range(5):
                        part(s*(1.43+k),-.8*side,1.32,.72,.57,.16,'f1cca2' if k%2 else 'a74341')
                    part(0,s*.58,6.53,.6,.61,.54,'ffe3b0')
                    part(0,s*.58,7.07,.82,.81,.14,'29363a')
                part(0,0,.66,.27,.27,6.65,'363f49',True)
                part(0,0,6.38,.32,1.84,.15,'29363a')
                counts['plaza_lamps']+=1
