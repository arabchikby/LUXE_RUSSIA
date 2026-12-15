"""LUXE civic sites. Positive Y points away from the street in each lot."""
from math import sin,cos,pi,hypot
from shapely import box,Point
from architecture import lathe,bake

# Location, rotation in quarter turns, main structure width, storeys, trim, wall.
SITES=[
 ('city','МЭРИЯ',181.577,670.994,0,42,3,'364d61','d8cdb4'),
 ('police','ПОЛИЦИЯ',672.517,1862.592,1,40,4,'254b80','e3d6bf'),
 ('traffic','ГИБДД',1403.819,101.205,3,39,2,'1c5392','d8cdb4'),
 ('rescue','МЧС',-1151.91,297.768,1,44,2,'c63726','bb5b39'),
 ('hospital','БОЛЬНИЦА',950.901,774.048,0,46,5,'177d82','d8cdb4'),
 ('bank','БАНК',279.387,1744.094,1,36,4,'116452','353b40'),
 ('press','НОВОСТИ',1714.502,1390.014,1,38,3,'683961','849591'),
 ('taxi','ТАКСИ',-387.447,2075.574,0,34,2,'e7a72b','49535f')
]
# Polylines in a 4 by 6 grid. Geometry lettering remains legible without a custom TXD.
LETTERS={
 'А':'0046 4620 0131','Б':'460600403303','В':'000636453303 33413000',
 'Г':'000646','Д':'00163640 00014140','И':'06004640','К':'0006 0346 0340',
 'Л':'0016264640','М':'0006234640','Н':'0006 0343 4046','О':'103041453616050110',
 'П':'00064640','Р':'000636453303','С':'4536160501103041','Т':'0646 2620',
 'Ц':'06014146 415150','Ч':'060343 4640','Ь':'06000333413000',
 'Э':'0516364541301001 2343','Я':'40461605031343 2300'
}
LETTERS.update({'А':'002640 1232','Б':'46060030413203','В':'000636453303 33413000',
                'Л':'00164640','Д':'01163641 00014140','Ь':'060030413303',
                'Ц':'06014146 415150','Я':'40461605041343 2300'})
def sign(m,quad,text,x,y,z,unit,color):
    for i,ch in enumerate(text):
        left=x+(i-len(text)/2)*6*unit
        for stroke in LETTERS[ch].split():
            pts=[(left+int(a)*unit,z+int(b)*unit) for a,b in zip(stroke[::2],stroke[1::2])]
            for (a,b),(c,d) in zip(pts,pts[1:]):
                length=hypot(c-a,d-b)
                if length==0:continue
                u,v=(c-a)*unit*.42/length,(d-b)*unit*.42/length
                quad(m,(a-u+v,y,b-v-u),(c+u+v,y,d+v-u),(c+u-v,y,d+v+u),(a-u-v,y,b-v+u),color)

GARAGES={'rescue','traffic','taxi'}

def exterior(env,role,title,w,floors,accent,wall):
    cube,quad=env['cube'],env['quad']
    m=[]
    def p(x,y,z,a,b,h,c,solid=False):cube(m,x,y,3+z,a,b,h,c,solid)
    def plane(x,y,z,a,h,c):
        quad(m,(x-a/2,y,z+3),(x+a/2,y,z+3),(x+a/2,y,z+h+3),(x-a/2,y,z+h+3),c)
    H=4.8+(floors-1)*3.65
    p(0,0,0,w,20,H,wall,True)
    p(0,0,H,w+.85,20.85,.39,'474844',True)
    p(0,-10.24,H-.47,w+.66,.57,.38,accent)
    p(0,-10.17,0,w,.34,.52,'353b40')
    # Rear service elevation and side bays.
    for s in (-1,1):
        p(s*(w/2-.24),-10.19,.06,.58,.5,H,accent)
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
                p(x,-10.12,z-.14,span-.23,.23,2.53,'253849')
                for dx in (-1,1):
                    plane(x+dx*span*.224,-10.255,z,span*.41,2.22,'677f8b' if role!='bank' else '425765')
                p(x,-10.31,z+1.6,span-.29,.105,.064,'c2c7c5')
                p(x,-10.3,z-.15,span-.19,.47,.12,'878987')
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
    p(0,-10.79,.025,4.72,.28,3.36,'425765')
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
    p(0,-15.32,3.98,12.2,.56,2.01,accent if role!='taxi' else '283038')
    sign(m,quad,title,0,-15.64,7.31,min(.226,11/(len(title)*6)),'ffcd47' if role=='taxi' else 'fff6d8')
    if role=='city':
        for i in (-4,-3,-2,2,3,4):
            x=i*4.28
            p(x,-12.2,0,1.1,1.1,H-.2,'f1ead7',True)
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
            p((i-17.5)*.89,-10.67,4.34,.89,.18,.43,'343738' if i%2 else accent)
            p((i-17.5)*.89,-10.67,4.77,.89,.18,.43,accent if i%2 else '343738')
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
    for j in range(12):flat(0,-32.2+j*1.14,3.68,.54,3.083,'f0efe8')
    return m


def lobby(env,role,title,accent):
    cube,quad=env['cube'],env['quad']
    m=[]
    def p(x,y,z,b,t,h,c,solid=False):cube(m,x,y,z+3,b,t,h,c,solid)
    p(0,0,-.3,26.4,20.4,.3,'b7b8ad',True)
    p(0,0,0,25.8,19.8,.075,'e0e0db' if role!='press' else '624128')
    p(0,0,4.45,26.2,20.2,.25,'f5f2e7',True)
    for side in [-1,1]:
        p(side*12.9,0,0,.2,20,4.45,'ece2d1',True)
        p(0,side*9.9,0,26,.2,4.45,'e0dbcc',True)
        p(side*12.72,0,.09,.15,19.6,.23,accent)
        for j in range(-3,4):
            p(side*12.76,j*2.66,.9,.105,2.4,2.79,'bcdbed')
            p(side*12.68,j*2.66,.93,.06,2.38,2.71,'b9dbdf')
            p(side*12.62,j*2.66,2.81,.07,2.5,.085,'fefae5')
        p(side*12.58,0,.83,.45,19.52,.11,'d7d7cb')
        for j in range(4):
            p(side*(1.74+j*2.96),0,4.29,.24,19.44,.15,'363c43')
            for i in range(-2,3):p(side*(1.74+j*2.96),i*3.74,4.21,.133,2.88,.09,'fff1cd')
        # Waiting area faces the central aisle.
        rows=2 if role in ('city','hospital','traffic') else 1
        for j in range(rows):
            x=side*((4.25 if rows==2 else 6.3)+j*3.91)
            for k in range(4):
                y=-6.59+k*1.19
                p(x,y,.09,1.04,1.13,.45,'38444a',True)
                p(x,y,.54,1.08,1.14,.12,accent)
                p(x+side*.47,y,.66,.15,1.13,.63,accent,True)
                p(x-side*.03,y+.54,.63,.86,.09,.24,'444a4a')
        # Open side passages to the staff area, solid reception and monitors.
        length={'bank':7.3,'hospital':5.84,'taxi':4.15,'press':3.68,'rescue':4.6}.get(role,6.52)
        surface={'city':'624128','bank':'344540','hospital':'f2f6f4','press':'20232c','police':'384956'}.get(role,accent)
        x=side*length/2
        p(x,3.09,.08,length-.015,1.21,1.09,surface,True)
        p(x,3.09,1.17,length,1.39,.12,'ddd6cd')
        p(x,2.443,.24,length-.11,.1,.085,'e9bd76')
        if role in ('city','press','bank'):
            for j in range(int(length/.27)):
                p(side*(j+.5)*.27,2.46,.32,.13,.16,.79,'a17c53' if role!='press' else '5c435c')
        if role in ('hospital','traffic','police'):
            p(x,2.42,.71,length-.08,.16,.33,accent)
        for i in ([length*.25,length*.75] if length>5 else [length*.58]):
            p(i*side,3.15,1.29,.12,.18,.38,'31363c')
            p(i*side,3.15,1.57,.96,.14,.58,'1e2932')
            p(i*side,3.067,1.62,.85,.04,.47,'586c7a')
        if role in ('bank','police'):
            for j in range(3):
                b=side*j*length/2
                if side<0 and not j:continue
                p(b,3.06,1.29,.077,1.26,1.69,'ad956c' if role=='bank' else '566576')
            p(x,2.57,2.85,length,.43,.31,surface)
            p(x,2.58,2.81,length-.13,.49,.058,'fff4ca')
        if role=='hospital':
            for j in range(4):
                p(side*(.85+1.38*j),2.96,2.86,.97,.24,.59,'1c3844')
                for k in range(2):
                    p(side*(.85+1.38*j),2.83,3.01+k*.18,.63,.04,.058,'96e9ca')
            p(side*3,2.92,3.54,6,.56,.27,'177d82')
            p(side*2.68,2.92,3.81,.06,.06,.64,'485662')
            p(side*2.68,-3.23,.084,.12,8.42,.012,'177d82')
            for j in (-1,1):
                p(side*6.76,j*2.42,.08,.54,.59,4.37,'eee9dd',True)
                p(side*6.76,j*2.42,.9,.57,.62,.62,'177d82')
        elif role=='press':
            # Twin studio backdrops, monitors and camera stands.
            p(side*6.06,4.67,.08,3.95,.49,3.87,'20232c',True)
            for j in (-1,1):
                for k in (-1,1):
                    p(side*6.06+j*.94,4.39,1.97+k*.67,1.81,.09,1.27,'55707b' if k*j>0 else '693669')
            p(side*6.06,4.31,.43,3.8,.12,.06,'edcbfd')
            lathe(m,side*4.98,.35,3.08,[(.48,0),(.48,.09),(.06,.16),(.06,1.59),(0,1.59)],'31363c')
            p(side*4.98,.35,1.61,.62,.89,.36,'1e2932',True)
            p(side*4.98,.35,.08,.13,.13,1.53,'31363c',True)
            p(side*4.98,.35,1.97,.35,.36,.07,'a03838')
        elif role=='city':
            for y in (-1.12,5.48):
                col=side*7.63
                p(col,y,.08,.91,.91,4.37,'ded8bf',True)
                for z in (.08,4.08):p(col,y,z,1.25,1.25,.36,'b0a489',True)
            for i in (-1,1):
                col=side*(3.27+i*1.38)
                lathe(m,col,1.8,6.06,[(.49,0),(.46,.32),(.39,.39),(0,.39)],'e6bd83',12)
                p(col,1.8,3.45,.041,.041,1,'afa184')
        elif role in ('taxi','rescue','traffic'):
            # Dispatch benches or an information panel facing the waiting area.
            b=side*(length+1.22)
            p(b,3.65,.08,1.51,.74,2.35,'31363c',True)
            p(b,3.25,.65,1.29,.09,1.62,'203445')
            for j in range(7):
                p(b,3.18,.78+j*.19,1.01,.07,.06,accent if j%3 else 'f2f2e9')
            if role=='taxi':
                for i in range(12):
                    p(side*(i+.5)*.33,2.44,.59,.33,.19,.33,'e7a72b' if i%2 else '343738')
            if role=='rescue':
                for i in range(3):
                    p(side*(6.99+1.04*i),2.1,.08,.99,.85,2.32,'a83b2d',True)
                    for j in range(4):p(side*(6.99+1.04*i),1.65,1.69+j*.12,.74,.061,.042,'482c2b')
                    p(side*(6.99+1.04*i),1.64,.46,.96,.095,.11,'efdf9c')
        for y in (-8.2,1.25):
            x=side*10.96
            p(x,y,.08,.82,.82,.85,'b6b3a7',True)
            for k in range(4):
                t=k*pi/4
                u,v=cos(t)*.68,sin(t)*.68
                pts=[(x-u,y-v,3.89),(x+u,y+v,3.89),(x+u,y+v,5.61),(x-u,y-v,5.61)]
                for ring in (pts,pts[::-1]):quad(m,*ring,'e2e6ac')
    p(0,-9.64,.08,4.32,.21,3.08,'7695ab')
    p(0,8.8,0,15,.66,4.38,accent,True)
    sign(m,quad,title,0,8.42,5.18,.228,'fff7da' if role!='taxi' else '203245')
    for j in range(13):p((j-6)*1.15,8.38,.12,.57,.19,1.47,'624128')
    if role in ('police','traffic','bank','city'):
        for side in (-1,1):
            for j in range(2):
                x=side*(8.92+j*1.77)
                p(x,7.49,.08,1.57,1.36,2.36,'384956',True)
                p(x,6.73,1.23,1.13,.22,.87,'1d3136')
                p(x,6.58,1.31,.92,.09,.71,'6899a4')
                p(x,6.64,.94,1.25,.52,.17,accent)
                p(x,6.75,2.24,1.37,.18,.079,'fff1cd')
        if role=='bank':
            for side in (-1,1):
                for j in range(3):
                    x,y=side*3.61,.69-j*2.4
                    lathe(m,x,y,3.08,[(.25,0),(.25,.07),(.046,.16),(.046,.95),(.095,1.06),(0,1.1)],'ad956c')
                    if j<2:p(x,y-1.2,.95,.063,2.41,.092,'116452')
    elif role=='hospital':
        for s in (-1,1):
            for i in range(2):
                x=s*(8.87+i*2.11)
                p(x,6.34,.08,1.15,2.66,.61,'758793',True)
                p(x,6.34,.69,1.23,2.75,.19,'fcfaf2')
                p(x,7.22,.88,.95,.6,.16,'cbc9b9')
                p(x,5.92,.89,1.24,1.57,.055,'67a9aa')
    elif role=='press':
        for s in [-1,1]:
            p(s*9.68,7.39,.08,4,.97,2.88,'23313f',True)
            for i in [-1,1]:p(s*9.68+i*.91,6.86,.89,1.67,.09,1.67,'55707b')
            for j in range(3):p(s*9.68+(j-1)*1.05,6.99,3.89,.55,.56,.39,'d4c29f')
    else:
        for s in [-1,1]:
            for j in range(5):
                x=s*(8.58+j*.77)
                p(x,8.37,.08,.74,1.16,2.52,'79868e',True)
                p(x,7.741,1.2,.52,.078,.32,accent)
                p(x,7.73,.95,.26,.12,.06,'302c2c')
    return m,bake(m,26,20,4.45,'showroom',0)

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
        parcels.append(site)
        env['planting_exclusions'].append(site)
        ext=('org',i,0)
        env['meshes'][ext]=mesh
        env['interior_origins'][ext]=(x,y,3)
        key=('int',i,11)
        ix,iy=-2550+122*i,-1146
        room,light=lobby(env,role,title,accent)
        env['meshes'][key]=room
        env['room_light'][key]=light
        env['room_types'][role]=key
        env['interior_origins'][key]=(ix,iy,820)
        env['entrances'].append(dict(kind=role,organization=title,door=pos(0,-12.95,4),
            outside_center=pos(0,0,4),inside=(ix,iy-7.6,821.08),center=(ix,iy,821.08),
            angle=(180-q*90)%360,key=key,exterior=ext,rooms=1,
            approach=pos(0,-39,4),drives=[[pos(s*15,-39,4),pos(s*15,-14 if role in GARAGES else -28,4)] for s in [-1,1]],
            camera=pos(6,-46,6.4),look=pos(0,-8,3.5+height*1.65)))
        counts['organizations']+=1
        counts['paths']+=1
        counts['parking_spaces']+=4 if role in GARAGES else 8
    return parcels
