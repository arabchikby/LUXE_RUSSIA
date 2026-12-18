"""Architectural joinery and room-specific props in local metric coordinates."""
from math import sin,cos,pi
from materials import rgb
INK='242c36'
MILK='edece6'
BRASS='cfa767'
GLOW='fff1cd'
STEEL='87959b'
PALE='d8d7c9'

def chamber(frame,quad,a,use,accent,seed,role):
    pt,b,p,spin,_,num,_,_,_,_,_,_,_=frame
    clinic=use in ('exam','lab','ward') or role=='hospital'
    formal=use in ('director','private','mayor','chief','council','meeting','business','billiards','lounge')
    works=use in ('equipment','workshop','lockers','stores','archive')
    media=use in ('studio','dispatch','editing','newsroom','support')
    wood=('976635','624128','be8965')[seed%3]
    trim='43878b' if clinic else BRASS if formal else accent
    backing='62829b' if clinic else wood if formal else '34353a' if media else '79868e' if works else '849591'
    light='c5e4e9' if clinic or media else GLOW
    # Panels mounted on real side walls. Winding points inward on both sides.
    def side(s,y,z,w,h,c,off=.11):
        x=s*(a-off)
        uv=[pt(x,y+s*u,z+t) for u,t in [(w/2,0),(-w/2,0),(-w/2,h),(w/2,h)]]
        quad(*uv,c)
    def top(x,y,z,w,d,c):
        quad(*[pt(x+i*w*.5,y+j*d*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],c)
    def file(x,y,z,col):
        top(x,y,z+.01,.41,.48,col)
        top(x+.018,y,z+.022,.327,.428,MILK)
        for j in range(4):top(x+.004,y+.102-j*.056,z+.035,.23-.021*(j%3),.016,STEEL)
        top(x+.16,y-.069,z+.047,.018,.212,INK)
    def bottle(x,y,z):
        spin(x,y,z,[(.061,0),(.061,.205),(.025,.247),(.025,.28),(0,.28)],'75a3ad',7)
        p(x,y-.062,z+.053,.099,.102,MILK)
    def clock(x,y,z):
        def disk(r,v,c):
            for j in range(0,12,2):
                def pos(k):return pt(x+r*cos(k*pi/6),v,z+r*sin(k*pi/6))
                quad(pt(x,v,z),pos(j),pos(j+1),pos(j+2),c)
            # Clock face indices.
        disk(.369,y,INK)
        disk(.33,y-.018,MILK)
        for j in range(12):p(x+.271*cos(j*pi/6),y-.032,z-.022+.271*sin(j*pi/6),.027,.044,INK)
        p(x,y-.052,z,.024,.225,INK)
        p(x+.078,y-.052,z-.017,.18,.035,INK)
    # Full-height millwork, dado rails, acoustic panels or ceramic wainscot.
    for s in (-1,1):
        side(s,4.25,.185,8.03,1.04,backing)
        side(s,4.25,1.205,8.03,.055,trim,.145)
        if formal or media:
            for i in range(8):
                side(s,1.01+i*.905,1.29,.845,1.93,backing,.126)
                side(s,1.01+i*.905,1.31,.043,1.89,INK,.14)
        # Continuous sliced crown trim, a service grille and recessed downlight apertures.
        b(s*(a-.33),4.3,3.258,.396,8.13,.047,backing)
        for j in range(4):
            top_y=2.98+j*.055
            quad(*[pt(s*(a-.33)+u,top_y+v,3.249) for u,v in [(-.15,0),(-.15,.031),(.15,.031),(.15,0)]],INK)
        if works or media:
            b(s*1.17,4.27,3.355,.113,8.26,.16,INK)
            for j in (2.92,5.5):b(s*1.17,j,3.332,.126,1.62,.035,light)
        else:
            b(s*(a-.135),3.23,1.39,.085,2.04,1.36,INK)
            side(s,3.23,1.448,1.931,1.248,MILK,.19)
            if formal or use=='staff':
                # Three layers of coloured hills in a framed landscape print.
                for j,col in enumerate(('9fb1b0','527878','2f4e58')):
                    for k in range(10):
                        side(s,2.447+.174*k,1.537,.178,.67-j*.205+.12*sin(k*.75+seed+j*2),col,.203+.014*j)
            else:
                side(s,3.23,2.42,1.92,.24,trim,.21)
                for i in range(3):
                    side(s,2.634+i*.59,1.63,.491,.69,'a6bec0',.216)
                    for j in range(4):side(s,2.63+i*.59,1.82+j*.092,.352-.066*(j%2),.027,MILK,.235)
    # Differing backdrops in each functional area.
    if use in ('council','meeting','theory','training','briefing'):
        p(0,8.031,.08,a*2-.24,3.42,backing)
        for s in (-1,1):
            for i in range(8):p(s*(1.938+i*.263),7.986,.12,.115,3.29,wood if formal else STEEL)
            b(2.18*s,7.876,.105,.066,.128,3.28,light)
            b(2.619*s,7.829,1.89,.464,.22,.912,INK)
            for j in range(7):p(2.619*s,7.694,2+j*.097,.376,.031,'4d535b')
        if formal:
            for j in range(3):
                for s in (-1,1):
                    bottle(s*.382,3.89+1.2*j,.86)
                    top(s*.68,4+j*1.2,.896,.198,.031,INK)
        else:
            for j in range(2):
                for s in (-1,1):file(s*1.68,4.38+1.78*j,.86,accent)
    elif use in ('studio','archive','equipment','stores','editing','dispatch'):
        if use=='dispatch':
            p(0,8.012,.078,a*2-.28,3.41,'34353a')
            for j in range(15):p((j-7)*.56,7.976,.2,.034,3.21,STEEL)
        if media:
            for s in (-1,1):
                b(s*3.55,7.77,.11,.42,.24,3.31,INK)
                p(s*3.55,7.621,.28,.132,2.92,accent)
                for j in range(5):p(s*3.55,7.603,.49+.51*j,.183,.106,GLOW)
    elif works:
        p(0,8.028,.09,a*2-.22,3.39,'79868e')
        for j in range(-3,4):
            p(j*1.12,7.996,.13,.094,3.24,STEEL)
            p(j*1.12,7.981,.81,1.12,.133,accent)
        clock(0,7.944,2.41)
    else:
        for s in (-1,1):
            p(s*(a+2.94)/2,8.303,.088,a-3.16,3.329,backing)
            b(s*3.043,8.047,.152,.112,.315,3.156,trim)
            b(s*3.348,8.132,1.344,.215,.172,.813,INK)
            p(s*3.348,8.032,1.398,.143,.703,light)
            if formal:
                # Drapery pleats at the edge of the reveal.
                for j in range(6):
                    p(s*(2.28+j*.123),7.888+.047*(j%2),.125,.14,3.161,
                      ('77736b','a89f8d')[j%2] if seed%2 else ('395661','526f79')[j%2])
            elif clinic:
                for j in range(3):p(s*(3.28+.227*j),8.244,2.51,.119,.436,light)
        b(0,8.044,3.029,6.13,.42,.206,wood if formal else MILK)
        p(0,7.807,3.048,6.033,.048,light)
    if use in ('consult','director','mayor','chief','intake','private','business'):
        # Task light, phone cradle, pen cup, and a dossier with separate sheets.
        x=-1.039
        spin(x,5.539,.88,[(.146,0),(.146,.035),(.026,.059),(.026,.494),(.224,.494),(.126,.713),(0,.713)],BRASS if formal else INK,9)
        p(x,5.314,1.382,.3,.04,GLOW)
        b(-.024,5.6,.886,.327,.211,.062,INK)
        b(-.124,5.593,.95,.077,.207,.04,STEEL)
        file(-.56,5.16,.941,accent)
        bottle(1.094,5.01,.882)
        for s in (-1,1):
            for j in range(3):
                p(s*3.42,4.622,.19+.218*j,.539,.184,wood)
                p(s*3.42,4.6,.307+.218*j,.23,.021,BRASS)
        if formal:
            for s in (-1,1):
                b(s*1.446,4.642,.224,.079,.084,.553,BRASS)
                p(s*.986,4.735,.294,.085,.364,BRASS)
    elif use in ('cash','registry'):
        for j in range(3):
            x=1.96*(j-1)
            top(x,4.479,1.21,.726,.272,INK)
            top(x,4.479,1.229,.654,.204,STEEL)
            b(x+.63,4.678,1.195,.262,.292,.14,INK)
            top(x+.63,4.68,1.354,.177,.136,'79bbc0')
            p(x,4.328,.28,1.731,.056,GLOW)
            b(x,4.469,2.298,1.908,.062,.064,STEEL)
            for k in range(4):p(x-.58+k*.38,4.42,2.239,.193,.069,accent)
        for j in range(4):b((j-1.5)*1.96,4.387,.16,.068,.084,.943,STEEL)
    elif use in ('dispatch','editing','newsroom','support'):
        for s in (-1,1):
            x=s*1.79
            file(x,4.49,.864,accent)
            b(x,4.219,.894,.641,.23,.157,'374051')
            for k in range(6):
                p(x+(k-2.5)*.089,4.086,.942,.05,.056,('8cc3aa','e5a56e','c05042')[k%3])
            b(x,4.233,1.05,.036,.046,.308,STEEL)
            b(x,4.233,1.349,.072,.086,.134,INK)
            b(x,4.113,.2,2.69,.09,.451,backing)
            p(x,4.048,.465,2.57,.039,trim)
            for i in (-1,1):b(x+i*1.244,4.117,.593,.083,.103,.19,INK)
    elif use in ('exam','lab','ward'):
        for s in (-1,1):
            x=s*3.77
            b(x,6.49,.08,.948,.79,2.427,MILK,True)
            for i in range(5):
                p(x,6.069,.155+i*.201,.865,.174,'a9c8c9')
                p(x,6.045,.233+i*.201,.324,.028,STEEL)
            p(x,6.068,1.229,.866,1.201,'477987')
            for j in range(3):
                p(x,6.042,1.26+j*.39,.84,.036,MILK)
                for i in range(4):
                    p(x+(i-1.5)*.186,6.021,1.296+j*.39,.136,.186+.053*((i+j)%2),('efede6','94c3ba','e9c99f')[(i+j)%3])
            if use=='ward' or (use=='exam' and s<0):
                x=2.751*s
                spin(x,5.29,.075,[(.25,0),(.23,.07),(.024,.129),(.024,2.418),(0,2.427)],STEEL,7)
                b(x,5.29,2.456,.514,.043,.047,STEEL)
                b(x-.188*s,5.29,2.087,.185,.104,.377,'a5d6d4')
                p(x-.188*s,5.219,2.185,.134,.158,MILK)
                b(x-.188*s,5.29,1.508,.023,.023,.58,PALE)
        if use=='lab':
            for j in (-1,0,1):
                for k in range(3):
                    p(j*1.74,4.242,.163+k*.231,1.669,.211,'b0d2cf')
                    p(j*1.74,4.211,.269+k*.231,.548,.036,STEEL)
                    p(j*1.74,4.964,1.236+k*.082,.518-.128*k,.027,'9ecbc3')
    elif use=='workshop':
        for s in (-1,1):
            x=s*2.39
            for k in range(9):
                p(x+(k-4)*.246,6.628,2.012,.13,.137+.09*(k%4),STEEL)
                p(x+(k-4)*.246,6.598,1.944,.062,.097,BRASS)
            for j in (-1,1):
                b(x+j*.934,5.973,1.098,.46,.621,.34,'56616c')
                p(x+j*.934,5.651,1.186,.312,.056,BRASS)
            b(x,6.57,2.649,2.632,.416,.085,GLOW)
    elif use=='lockers':
        for s in (-1,1):
            for i in range(4):
                x=s*2.39+(i-1.5)*.729
                p(x+.233,6.443,1.011,.055,.263,INK)
                for j in range(3):p(x,6.443,.31+.071*j,.369,.029,INK)
            for i in range(3):top(s*2.39,4.3+(i-1)*.151,.601,2.56,.027,INK)
    elif use in ('archive','equipment','stores'):
        for s in (-1,1):
            for j in range(4):
                for i in range(3):
                    x=s*2.39+(i-1)*.87
                    p(x,5.101,.48+j*.704,.261,.038,INK)
                    p(x,5.101,.577+j*.704,.31,.032,accent)
    elif use=='studio':
        for j in (-1,1):
            b(j*1.22,5.96,1.194,.194,.14,.041,INK)
            b(j*1.22,5.96,1.231,.024,.024,.295,STEEL)
            b(j*1.22,5.96,1.521,.069,.174,.07,INK)
            b(j*2.031,5.516,3.17,1.156,.641,.287,INK)
            p(j*2.031,5.169,3.214,.981,.151,GLOW)
        for j in range(3):p(0,5.69,.31+j*.106,2.936,.032,accent)
    elif use=='billiards':
        for s in (-1,1):
            for j in range(8):top((j-3.5)*.479,5.26+s,1.03,.04,.04,MILK)
            b(s*1.462,4.421,.086,.164,.162,.759,BRASS)
            p(s*1.47,4.15,.868,.561,.047,BRASS)
        for j in range(4):
            x=3.745+.115*j
            b(x,7.881,.292,.046,.046,1.924,BRASS)
            b(x,7.881,.293,.066,.066,.62,INK)
        for z in (.232,1.861):b(3.914,7.89,z,.79,.214,.111,wood)
    elif use in ('staff','lounge'):
        file(-.603,4.637,.582,accent)
        b(3.57,5.91,1.112,.531,.649,.711,INK)
        p(3.57,5.559,1.467,.359,.202,STEEL)


def household(cube,quad,m,w,d,h,kind,seed):
    """Stay inside existing furniture footprints and keep clear of the hall."""
    def b(x,y,z,u,v,t,c):cube(m,x,y,z+3,u,v,t,c,False)
    def top(x,y,z,u,v,c):
        quad(m,*[(x+i*u/2,y+j*v/2,3+z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],c)
    def card(x,y,z,u,v,c):
        quad(m,(x-u/2,y,z+3),(x+u/2,y,z+3),(x+u/2,y,z+3+v),(x-u/2,y,z+3+v),c)
    color=('42686c','90674e','667ea0','90634f','537567')[seed%5]
    for s in (-1,1):
        if kind in ('warehouse','showroom'):
            for t in (-1,1):
                y=d*t*.27
                if kind=='warehouse':
                    if t>0 and s==(1 if seed%2 else -1):continue
                    for i in range(3):
                        x=s*(4+3*i)
                        for k in range(3):
                            z=.25+k*.433
                            card(x,y-d*.155-.024,z,1.339,.42,('886047','a78760','5f6b6d')[(k+seed+i)%3])
                            card(x,y-d*.155-.042,z+.024,.12,.382,PALE)
                            card(x-.341,y-d*.155-.058,z+.132,.31,.184,MILK)
                            for n in range(5):card(x-.413+.036*n,y-d*.155-.075,z+.177,.019,.094,INK)
                        # Tie straps and end caps on the accessible aisle side.
                        for j in (-1,1):b(x+j*.492,y,1.481,.082,d*.309,.045,'bd873b')
                else:
                    x=s*w*.23
                    for j in (-1,1):
                        b(x+j*1.82,y-.207,1.684,.29,.14,.617,INK)
                        card(x+j*1.82,y-.291,1.826,.216,.37,'7db3c0')
                        for n in range(3):card(x+j*1.82,y-.309,1.936+n*.066,.147,.023,MILK)
                    for i in range(4):
                        top(x,y-2.53+i*.126,.141,3.98,.054,color)
            continue
        x=s*(w*.5-1.3)
        y=d*.27
        if (seed%2+(s>0))%2:
            # Mixer, spice canisters, draining board and cabinet pulls.
            b(x+s*.344,y-.902,1.108,.039,.04,.33,STEEL)
            b(x+s*.199,y-.902,1.438,.334,.04,.042,STEEL)
            b(x+s*.034,y-.902,1.361,.04,.04,.083,STEEL)
            for j in range(4):top(x,y-.499+j*.062,1.073,.52,.029,STEEL)
            for j in range(3):
                b(x+s*.214,y-.091+j*.161,1.059,.134,.139,.202+j*.063,(MILK,color,PALE)[j])
                b(x+s*.214,y-.091+j*.161,1.261+j*.063,.149,.149,.04,BRASS)
        else:
            for i in range(4):top(x,y-.893+.077*i,.751,1.858,.027,color)
            b(x+s*.203,y-1.808,.608,.226,.099,.076,INK)
        y=-y
        if (seed%2+(s>0))%2:
            for i in (-1,1):
                top(x,y+i*.648,.921,.75,.606,color)
                # Turned porcelain with a raised lip, cup and coffee surface.
                from architecture import lathe
                yy=y+i*.648
                lathe(m,x,yy,3.928,[(.121,0),(.175,.042),(.158,.045),(.116,.019),(0,.019)],'859597',12)
                px=x+s*.267
                lathe(m,px,yy+.174,3.929,[(.055,0),(.066,.135),(.054,.135),(.052,.109)],'55757c',9)
                lathe(m,px,yy+.174,4.039,[(.051,0),(0,0)],'502f21',9)
                top(x,yy-.227,.936,.296,.026,STEEL)
                top(x,yy+.231,.936,.254,.022,STEEL)
                for k in (-1,0,1):top(x-s*.155,yy+.232+k*.019,.936,.072,.012,STEEL)
                top(x+s*.096,yy-.227,.947,.137,.037,INK)
                b(x-s*1.336,yy,.577,.041,.415,.364,color)
                b(x-s*1.126,yy,.525,.451,.477,.049,color)
            if kind!='villa':
                lathe(m,x,y,3.923,[(.107,0),(.124,.137),(.06,.253),(.061,.306),(.042,.306)],color,12)
                for j in (-1,0,1):
                    b(x+j*.029,y,1.22,.015,.017,.18+.046*j,'54734d')
                    lathe(m,x+j*.043,y,4.379+.046*j,[(.022,0),(.056,.06),(.043,.094),(0,.084)],'d69259' if j else MILK,7)
        else:
            for j in range(3):
                b(x-s*1.577,y+.246,.552+j*.046,.411-j*.032,.302,.042,(color,MILK,'7e563e')[j])
            b(x-s*1.577,y-.317,.554,.183,.331,.036,INK)
            for j in range(4):top(x-s*1.577,y-.423+j*.067,.601,.122,.019,STEEL)
        for t in (-1,1):
            for i in range(3 if w>12 else 0):
                u=s*(2.69+i*.85)
                # Recessed panel mouldings sit flush with the door face.
                if kind!='villa':
                    depth=t*(d/2-1.236)
                    for z in (.323,1.911):
                        quad(m,*[(u+t*a,depth,3+z+j) for a,j in ((-.32,0),(.32,0),(.32,.041),(-.32,.041))],'906141')
                    for k in (-1,1):
                        quad(m,*[(u+k*.309+t*a,depth,3+z) for a,z in ((-.014,.36),(.014,.36),(.014,1.91),(-.014,1.91))],'906141')
                b(u+s*.274,t*(d/2-1.251),.976,.044,.064,.267,BRASS)
            # Folded curtains and short ceiling-mounted rail on the bedroom side.
            if t>0 and (seed%2+(s>0))%2:continue
            b(s*(w/2-.525),t*d*.27,2.828,.098,3.21,.059,STEEL)
            for j in (-1,1):
                for i in range(3):
                    b(s*(w/2-.511-.059*(i%2)),t*d*.27+j*(1.22+i*.116),1.178,.071,.133,1.651,
                      color if i%2 else 'c5ac92')

def streetside(cube,quad,m,w,d,H,kind,seed):
    f=-d/2
    def b(x,y,z,u,v,h,c):cube(m,x,f-y,z+3,u,v,h,c,False)
    def p(x,y,z,u,h,c):
        quad(m,(x-u/2,f-y,z+3),(x+u/2,f-y,z+3),(x+u/2,f-y,z+3+h),(x-u/2,f-y,z+3+h),c)
    shade=('784838','375461','506844','936542','384767','5c3a42')[seed%6]
    if kind in ('villa','cottage','club','shed'):
        # Panelled front door and a wall-mounted letter box.
        for i in (-1,1):
            p(i*.372,.251,.185,.629,.556,shade)
            p(i*.372,.268,.235,.535,.454,'976635')
            p(i*.372,.251,1.429,.629,.642,shade)
            p(i*.372,.269,1.484,.534,.514,'97b2ba' if seed%2 else 'be8965')
            p(i*.372,.283,1.688,.536,.041,shade)
        b(1.31,.268,1.148,.599,.292,.389,shade)
        p(1.31,.434,1.411,.426,.051,INK)
        b(1.31,.299,1.53,.637,.34,.054,STEEL)
        if kind!='shed':
            for s in (-1,1):
                b(s*2.23,2.106,1.672,.237,.243,.474,INK)
                p(s*2.23,2.237,1.737,.173,.334,GLOW)
                # A small canopy-mounted lantern instead of a floating light.
                for j in (-1,1):p(s*2.23+j*.063,2.253,1.731,.023,.342,BRASS)
    elif kind in ('warehouse','showroom'):
        for s in (-1,1):
            x=s*w*.235
            for k in range(4):
                u=x+(k-1.5)*1.014
                p(u,.542,2.115,.893,.586,INK)
                p(u,.563,2.165,.783,.491,'427188')
            if kind=='warehouse':
                b(x+s*2.966,.276,1.19,.472,.351,.803,'485055')
                for j in range(3):p(x+s*2.966,.469,1.314+j*.199,.188,.117,('83c46e',BRASS,'984139')[j])
    else:
        # Striped awnings or a metal sunshade over the shops.
        for s in (-1,1):
            x=s*(w*.25+.65)
            if w>=14:
                span=w*.5-2.81
                runs=7 if seed%3==1 else 5
                for i in range(runs):
                    u=x+(i+.5-runs/2)*span/runs
                    c=shade if i%2==0 or seed%3==1 else PALE
                    l,r=u-span/runs/2,u+span/runs/2
                    quad(m,(l,f-1.68,5.41),(r,f-1.68,5.41),(r,f-.34,5.86),(l,f-.34,5.86),c)
                    p(u,1.689,2.234,span/runs,.183,c)
                b(x,1.69,2.195,span+.064,.073,.055,STEEL)
            for j in range(1,int(H/3.55),3):
                # Small louvred vent on the side wall clear of front shop signage.
                y=d*.32
                for k in range(4):
                    z=3+j*3.55+.21+k*.104
                    quad(m,*[(s*(w/2+.267),y+s*r,z+t) for r,t in ((-.48,0),(.48,0),(.48,.068),(-.48,.068))],STEEL)


def civic_trim(b,p,w,H,role,accent,floors,garage):
    from streetfinish import digits
    # Exterior doors seen on approach. Polished kick plates, hinges, transom,
    # weather strips and accessible door contrast markers are all within the sill.
    for s in (-1,1):
        p(s*1.135,-11.024,.09,2.142,.154,STEEL)
        for j in range(7):p(s*(.39+j*.261),-11.042,1.629,.153,.069,MILK)
        for j in (0,1,2):b(s*2.263,-11.036,.35+j, .119,.135,.19,INK)
        b(s*1.652,-11.064,2.559,.726,.147,.119,STEEL)
        b(s*.223,-11.14,.944,.086,.032,.823,BRASS)
        for j in range(3):p(s*4.872,-14.626,.613+j*.151,.399,.059,accent)
        # Secondary wing panels have varied reveals on both sides of the site.
        for j in range(floors):
            z=1.26+j*3.65
            for k in (-2,-1,0,1,2):
                b(s*(w*.5+.137),k*3.64,z,.076,.082,1.894,STEEL)
                b(s*(w*.5+.145),k*3.64,z+1.38,.107,2.19,.084,MILK)
        if garage:
            n=4 if w>37 else 3
            span=(w*.5-6.1)/n
            for j in (0,2):
                count=min(2,n-j)
                x=s*(5.64+span*(j+count*.5))
                width=span*count-.42
                for k in range(4):
                    xx=x+(k-1.5)*width*.197
                    p(xx,-10.902,2.174,width*.178,.446,'427188')
                    p(xx,-10.931,2.523,width*.17,.042,'91aeb9')
                b(x,-10.918,3.24,1.046,.162,.533,INK)
                digits(str(1+j//2+2*(s>0)),x,-11.021,3.353,.314,
                       lambda a,d,l,h,y,c:p((a+d)*.5,y,l,d-a,h,c))
                for i in (-1,1):
                    for k in range(2):p(x+i*(width/2-.34),-11.557,.34+k*.313,.177,.137,INK)
        elif role=='city':
            for i in (2,3,4):
                x=s*i*4.28
                for j in range(5):p(x+(j-2)*.161,-12.831,1.25,.049,H-3.47,'c3bda9')
        elif role=='hospital':
            for i in range(3):
                x=s*(7.25+i*6.94)
                b(x,-13.9,.076,.459,.459,.694,accent)
                p(x,-14.149,.446,.457,.101,GLOW)
            for j in range(6):
                u=s*(8.22+2.31*j)
                b(u,-13.219,4.132,1.278,.352,.111,GLOW)
        else:
            # A different pattern of brise-soleil for each branch.
            bays={'bank':6,'tbank':10,'alfa':3,'mts':4,'psb':5,'ozon':4,'vtb':5,'press':7}.get(role,4)
            start=6.17
            width=(w/2-start-.59)/bays
            for j in range(bays):
                u=s*(start+(j+.5)*width)
                b(u,-10.507,3.474,width-.11,.989,.139,INK if role in ('clubhouse','tbank') else accent)
                p(u,-11.021,3.492,width-.227,.039,GLOW)
                for k in range((j+floors)%4):
                    p(u,-10.451,3.316-.118*k,width-.162,.052,STEEL)
