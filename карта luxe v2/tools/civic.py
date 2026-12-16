"""LUXE civic sites. Positive Y points away from the street in each lot."""
from math import sin,cos,pi,hypot
from shapely import box,Point
from architecture import lathe
from suites import suite

# Location, rotation in quarter turns, main structure width, storeys, trim, wall.
SITES=[
 ('city','МЭРИЯ',181.577,670.994,0,42,3,'364d61','d8cdb4'),
 ('police','ПОЛИЦИЯ',672.517,1862.592,1,40,4,'254b80','e3d6bf'),
 ('traffic','ГИБДД',1403.819,101.205,3,39,2,'1c5392','d8cdb4'),
 ('rescue','МЧС',-1151.91,297.768,1,44,2,'c63726','bb5b39'),
 ('hospital','БОЛЬНИЦА',950.901,774.048,0,46,5,'177d82','d8cdb4'),
 ('bank','СБЕР',279.387,1744.094,1,36,4,'137948','353b40'),
 ('press','НОВОСТИ',1714.502,1390.014,1,38,3,'683961','849591'),
 ('taxi','ТАКСИ',-387.447,2075.574,0,34,2,'e7a72b','49535f'),
 ('alfa','АЛЬФА',-2020.362,2122.899,2,32,3,'b92529','d6ddd8'),
 ('vtb','ВТБ',2231.542,861.834,0,40,5,'144483','849591'),
 ('tbank','Т-БАНК',2199.235,-1241.221,1,36,2,'e1ad2d','353b40'),
 ('ozon','ОЗОН БАНК',-2199.764,-2046.563,0,32,2,'1d59bb','d8cdb4'),
 ('psb','ПСБ',-1785.498,365.13,1,38,3,'27395a','bb5b39'),
 ('mts','МТС БАНК',-491.605,-1718.412,1,29,2,'bc2e38','d9d4c5'),
 ('taxiriver','РЕЧНОЕ',1218.319,-1770.672,1,32,2,'237d70','647ba3'),
 ('taxidock','ПОРТ',2407.916,-1096.181,0,40,3,'bc6333','bb5b39'),
 ('garage','БОКС',1129.433,2071.758,0,38,2,'804238','bb5b39'),
 ('pier','ДОК',2362.275,-2121.376,2,41,2,'345166','79868e'),
 ('clubhouse','КЛУБ',-1739.696,-2283.193,1,32,2,'553a47','a25842')
]
BANKS=('bank','alfa','vtb','tbank','ozon','psb','mts')
TAXIS=('taxi','taxiriver','taxidock')
CLUBS=('garage','pier','clubhouse')
def category(role):
    return 'bank' if role in BANKS else 'taxi' if role in TAXIS else 'club' if role in CLUBS else 'service'
from frontage import sign,elevation,forecourt

GARAGES={'rescue','traffic','garage','pier',*TAXIS}

def exterior(env,role,title,w,floors,accent,wall):
    variant=role
    if role in TAXIS:role='taxi'
    cube,quad=env['cube'],env['quad']
    m=[]
    def p(x,y,z,a,b,h,c,solid=False):cube(m,x,y,3+z,a,b,h,c,solid)
    def plane(x,y,z,a,h,c):
        quad(m,(x-a/2,y,z+3),(x+a/2,y,z+3),(x+a/2,y,z+h+3),(x-a/2,y,z+h+3),c)
    H=4.8+(floors-1)*3.65
    finish={'city':'e3d6bf','hospital':'d6ddd8','police':'e1cead','traffic':'849591','taxi':'79868e'}.get(role,wall)
    p(0,0,0,w,20,H,finish,True)
    p(0,0,H,w+.85,20.85,.39,'474844',True)
    p(0,-10.24,H-.47,w+.66,.57,.38,accent)
    p(0,-10.17,0,w,.34,.52,'353b40')
    # Rear service elevation and side bays.
    for s in (-1,1):
        p(s*(w/2-.24),-10.19,.06,.58,.5,H,accent if role not in ('city','bank') else wall)
        p(s*w*.285,2,H+.39,4.4,3.4,1.44,'79868e',True)
        for j in range(floors):
            z=1.26+j*3.65
            for k in range(-2,3):
                p(s*(w/2+.05),k*3.64,z,.12,2.12,1.91,'677f8b')
                p(s*(2+k+2)*w/14,10.05,z,1.84,.12,1.92,'425765')
    for s in (-1,1):
        n=4 if w>37 else 3
        span=(w/2-6.1)/n
        for k in range(n):
            x=s*(5.64+span*(k+.5))
            p(x+span*.48*s,-10.17,.5,.24,.37,H-1,'d9d6cb' if role!='bank' else '68887e')
            for j in range(floors):
                if j==0 and role in GARAGES:continue
                z=1.06+j*3.65+(.67 if j else 0)
                # Set the glass behind a projecting jamb and reveal.
                b=span*{'city':.61,'police':.68,'rescue':.72,'hospital':.84,'taxi':.81}.get(role,.92)
                h=2.07 if role in ('rescue','traffic','taxi') else 2.32
                if role in ('bank','press','vtb','ozon'):z-=.3;h=2.98
                frame={'city':'eae4d1','hospital':'eaf1ec','police':'f2ede0'}.get(role,'37434a')
                p(x,-10.12,z-.12,b+.23,.27,h+.24,frame)
                plane(x,-10.269,z-.044,b+.085,h+.088,'24333f')
                glass=['425765','677f8b','55707b','425765','97b2ba']
                for dx in (-1,1):
                    tone=glass[(3*j+k*7+s+dx)%len(glass)]
                    if role in ('bank','press','vtb','ozon'):tone=['224965','427188','314957'][(3*k+j+dx+s)%3]
                    plane(x+dx*b*.25,-10.29,z,b*.48,h,tone)
                p(x,-10.339,z+h*.72,b,.12,.078,frame)
                p(x,-10.339,z,.077,.12,h,frame)
                p(x,-10.331,z-.17,b+.34,.52,.143,'a7afb0')
                if role in ('city','police'):
                    p(x,-10.22,z+h+.12,b+.42,.52,.17,'e7e1d0')
                if (k+j*3+s)%5==0 and role not in ('city','bank','hospital'):
                    # Facade-mounted condenser with separate louvres.
                    p(x,-10.34,z-.93,1.16,.62,.67,'c9c8bc')
                    for r in range(5):p(x-.08,-10.67,z-.81+.093*r,.8,.044,.042,'545e62')
            if role in GARAGES and k%2==0:
                width=span*2-.42 if k+1<n else span-.42
                x+=s*(width-span+.42)/2
                p(x,-10.44,.02,width,.52,4.1,'bfc2c3',True)
                p(x,-10.72,2.11,width,.08,.64,'374854')
                for u in (-1,1):
                    p(x+u*(width/2),-10.64,0,.28,.42,4.29,accent)
                    p(x+u*(width/2-.34),-11.44,0,.18,.2,.95,'d29b27',True)
    for j in range(1,floors):p(0,-10.29,4.72+(j-1)*3.65,w+.36,.65,.21,'e4e2de')
    # Recessed entrance, continuous curtain wall, canopy and raised letter sign.
    p(0,-10.32,.02,10.84,.68,H-.08,'263744')
    for j in range(1,floors):
        for i in range(-2,3):plane(i*2.04,-10.692,5.05+(j-1)*3.65,1.93,3.28,'55707b')
    p(0,-10.79,.025,4.72,.28,3.36,'7695ab')
    for i in (-1,0,1):p(i*2.29,-10.96,0,.102,.105,3.39,'c2c7c5')
    p(0,-10.96,2.73,4.68,.105,.11,'c2c7c5')
    for s in (-1,1):
        p(s*.23,-11.06,.87,.062,.13,1.02,'e4e2de')
        plane(s*1.16,-10.94,.79,2.13,.113,accent)
    for s in (-1,1):
        p(s*3.74,-10.73,.22,2.5,.19,3.04,'677f8b')
        p(s*5.44,-10.41,0,.64,1.39,H+.75,accent,True)
        p(s*5.45,-11.15,.28,.10,.12,H+.14,'f7e5b4')
        p(s*4.88,-14.4,0,.42,.42,3.69,'525962',True)
        p(s*4.88,-14.4,0,.68,.68,.46,'808388')
    p(0,-12.77,3.6,12.36,5.79,.42,accent,True)
    p(0,-15.72,3.69,12.13,.085,.085,'f9dfae')
    plate={'tbank':'242626','city':'263746','bank':'1a3d36','taxi':'283038','rescue':'962b23','hospital':'126368'}.get(role,accent)
    p(0,-15.31,3.91,12.2,.56,1.34,plate,True)
    p(0,-15.31,5.25,12.39,.71,.093,'bec4c2')
    p(0,-15.63,4.02,12.2,.13,.045,'b89968')
    sign(m,quad,title,0,-15.65,7.195,.137,'ffcd47' if variant in ('tbank','taxi') else 'fff6e7')
    if role=='city':
        for i in (-4,-3,-2,2,3,4):
            x=i*4.28
            p(x,-12.2,0,.96,.96,H-.2,None,True)
            lathe(m,x,-12.2,3,[(.79,.53),(.79,.7),(.69,.78),(.67,.94),(.62,1.04),
                  (.56,H-1.89),(.64,H-1.8),(.64,H-1.67),(.58,H-1.58),(.78,H-1.21),
                  (.82,H-1.13),(.82,H-.69)],'f2ecda',16)
            for z in (0,H-.69):p(x,-12.2,z,1.56,1.56,.54,'c7c2ba',True)
        p(0,-11.7,H-.34,w+1,4.85,.81,'d9d3c3',True)
        for j,c in enumerate(['c13939','2e57a2','fafafa']):p(1.63,0,H+3.14+j*.61,3.24,.085,.61,c)
        p(0,0,H+.3,.12,.12,5,'495665')
    if role in ('police','traffic'):
        for j,c in enumerate(['c33839','2b58ad','f5f5ee']):
            p(0,-10.92,H-1.68+j*.36,9.7,.22,.35,c)
        for s in (-1,1):
            p(s*(w*.5-1.6),-10.62,0,1.37,.58,H+1.19,accent,True)
    if role=='hospital':
        p(0,-10.48,H-4.13,6.7,1.21,5.52,accent)
        p(0,-11.14,H-3.2,1.18,.13,3.5,'f4fff4')
        p(0,-11.15,H-2.04,3.49,.13,1.18,'f4fff4')
        for s in (-1,1):
            p(s*14,-12.11,4.23,16,4.3,.31,accent)
    if role=='bank':
        for i in range(-5,6):p(i*.94,-10.8,6.17,.12,.47,H-5.4,'c9aa75')
    if role in ('press','rescue'):
        a=-w*.34
        p(a,0,H+.3,5.9,6.2,5.6,accent,True)
        p(a,-3.21,H+3.21,5.46,.25,1.5,'677f8b')
        if role=='press':
            p(a,0,H+5.9,.34,.34,15.25,'e4dbcd')
            for j in range(5):p(a,0,H+6.45+3*j,.38,.38,1.49,'c93730')
            for j in (-1,1):p(a+j*1.11,0,H+11,.47,.5,3.2,'e4e4de')
    if role=='taxi':
        for i in range(36):
            p((i-17.5)*w/36,-10.67,4.34,w/36,.18,.43,'343738' if i%2 else accent)
            p((i-17.5)*w/36,-10.67,4.77,w/36,.18,.43,accent if i%2 else '343738')
    # District-specific rooflines, sun screens and bay trim.
    if role=='city':
        for y,trim in [(-14.07,'bcb6a2'),(-14.17,'ebe2c8')]:
            for s in (-1,1):
                length=17 if y>-14.1 else 14
                top=H+(3.63 if y>-14.1 else 3.14)
                a,b=(0,y,3+H+.47),(length*s,y,3+H+.47)
                v=(s*1.36,y,top+3)
                u=(0,y,top+3)
                quad(m,*( (a,b,v,u) if s>0 else (b,a,u,v) ),trim)
        lathe(m,0,-12,H+3.47,[(.9,0),(.55,2.4),(0,2.4)],'ddd4bb',12)
    elif role=='bank':
        for s in (-1,1):
            for i in range(7):
                p(s*(6.47+1.83*i),-10.7,.32,.18,1.07,H+.45,'ba9c67')
            p(s*11.98,-10.88,H+.39,12.56,2.16,.48,'344540',True)
        p(0,-10.58,H+.39,11.91,1.74,1.52,'253c36',True)
    elif role=='hospital':
        for s in (-1,1):
            for i in range(3):
                p(s*(7.25+6.94*i),-13.9,0,.42,.42,4.23,'e2e2db',True)
            for j in range(4):
                p(s*14.35,-10.58,7.93+3.65*j,16.94,1.17,.24,'f4f6eb')
            p(s*12.45,-10.87,H+.39,13.7,1.28,.73,'177d82',True)
            # Suspended channel above the ambulance drop-off.
            p(s*14,-14.21,3.77,16,.29,.63,'edf4ed')
            p(s*14,-14.39,3.98,15.4,.1,.18,'177d82')
    elif role=='press':
        for s in (-1,1):
            for j in range(6):
                p(s*12.19,-10.65,3.97+j*.35,13.56,.6,.127,'482e4a' if j%2 else 'aba8ac')
            for j in (-1,1):
                p(s*12.18+j*5.93,-10.58,.1,.54,.85,H+.82,'482e4a',True)
    elif role=='rescue':
        for s in (-1,1):
            p(s*13.91,-10.95,4.22,16.25,1.19,.64,'c63726')
            p(s*13.91,-11.58,4.41,15.91,.1,.21,'f1ece3')
            for k in range(2):
                x=s*(9.61+7.94*k)
                for j in (-1,0,1):
                    p(x+j*2.26,-10.82,2.14,2.06,.1,.59,'627989')
                for j in range(4):p(x,-10.73,.33+.44*j,7.41,.085,.044,'858688')
    elif role=='police':
        for s in (-1,1):
            p(s*12.71,-10.64,3.69,14.46,.91,.85,'254b80')
            p(s*12.71,-11.12,3.82,14.29,.12,.13,'f2f2f2')
            for j in range(5):
                p(s*4.53,-10.96,4.52+j*2.15,1.21,.58,2.01,'254b80')
    # Forecourt with two vehicle entrances, marked bays and marked pedestrian aisle.
    def flat(x,y,w,d,z,c):
        quad(m,(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z),c)
    flat(0,-2,51,34,3.056,'ada696')
    flat(0,-26,48,14,3.064,'494e55')
    flat(0,-34.28,4.65,7.45,3.067,'aca99e')
    for s in (-1,1):
        flat(15*s,-35,7,6,3.068,'494e55')
        bays=2 if role in GARAGES else 4
        if role in GARAGES:flat(13*s,-15,18,8.4,3.066,'494e55')
        for j in range(bays+1):flat((5.4+3.17*j)*s,-22.2,.104,5.63,3.084,'f1efda')
        for j in range(bays):flat((6.99+3.17*j)*s,-19.46,3.1,.094,3.086,'ede9db')
        for j in range(0 if role in GARAGES else 3):
            x=s*(6+j*7)
            p(x,-17.48,.04,4.65,1.06,.52,'808388',True)
            p(x,-17.48,.56,4.49,.93,.53,'506934')
            for k in (-1,0,1):
                p(x+k*1.4,-17.48,1.09,1.38,.78,.12,'617b45')
        for y in [-31.65,-17]:
            p(s*23,y,0,.15,.15,5.97,'394452',True)
            p(s*23,y,5.95,.88,.56,.14,'30424e')
            p(s*23,y,5.9,.67,.4,.06,'fff4d7')
    if role in CLUBS:
        flat(0,-26,3.46,14,3.087,'b7b8ad')
    else:
        for j in range(13):flat(0,-32.2+j*1.04,3.31,.438,3.083,'f0efe8')
    from branches import branch
    branch(m,p,quad,variant,w,H,accent)
    elevation(m,quad,p,plane,role,w,H,accent)
    forecourt(m,quad,p,flat,role,accent,role in GARAGES)
    from details import civic_trim
    civic_trim(p,plane,w,H,variant,accent,floors,role in GARAGES)
    return m


def place(env):
    blocks,road,land,rotate,counts=[env[k] for k in ('blocks','road','islands','rotate','counts')]
    parcels=[]
    for i,(role,title,x,y,q,width,height,accent,wall) in enumerate(SITES):
        mesh,pos=rotate(exterior(env,role,title,width,height,accent,wall),x,y,q)
        a,b=pos(-27,-34,3),pos(27,20,3)
        site=box(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]))
        assert land.covers(site) and road.distance(site)>2.45,role
        assert all(site.distance(g)>2.5 for g in blocks),role
        assert not site.intersects(env['driveway']),role
        assert all(site.distance(g)>5 for g in parcels),role
        parcels.append(site)
        env['planting_exclusions'].append(site)
        ext=('org',i,0)
        env['meshes'][ext]=mesh
        env['interior_origins'][ext]=(x,y,3)
        key=('int',i,11)
        ix,iy=-2550+122*i,-1146
        room,light,layout=suite(env,role,title,accent)
        env['meshes'][key]=room
        env['room_light'][key]=light
        env['room_types'][role]=key
        env['interior_origins'][key]=(ix,iy,820)
        env['entrances'].append(dict(kind=role,organization=title,category=category(role),door=pos(0,-12.95,4),
            outside_center=pos(0,0,4),inside=(ix,iy-7.6,821.08),center=(ix,iy,821.08),
            angle=(180-q*90)%360,key=key,exterior=ext,rooms=len(layout['halls'])+len(layout['rooms']),layout=layout,
            approach=pos(0,-39,4),drives=[[pos(s*15,-39,4),pos(s*15,-14 if role in GARAGES else -28,4)] for s in [-1,1]],
            camera=pos(6,-46,6.4),look=pos(0,-8,3.5+height*1.65)))
        counts['organizations']+=1
        counts['banks' if role in BANKS else 'taxi_depots' if role in TAXIS else 'club_bases' if role in CLUBS else 'public_services']+=1
        counts['courtyard_trees']+=4
        counts['paths']+=1
        counts['parking_spaces']+=4 if role in GARAGES else 8
    return parcels
