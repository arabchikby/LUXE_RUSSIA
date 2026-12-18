"""Non-civic floor plans and fittings. Distances are in metres."""
from math import cos,sin,pi
from architecture import lathe
from materials import rgb

INK='293039'
STEEL='a0abad'
OAK='976635'
DARK='624128'
CREAM='f0e4d3'
LIGHT='fff1cd'

def connected(kind,index,s):
    return (index%2+(s>0))%2 and (kind=='villa' or index%5 in (1,2,4))

def opening(kind,index,s,t,d):
    # The full-height bedroom wall stays private. Selected public rooms have
    # an open portico, a broad arch, or a regular single doorway.
    mode=(index%2+(s>0))%2
    if t>0 and not mode:return 1.
    if kind=='villa':
        return (1.83,2.94,3.54,4.64)[(index+mode*2+t)%4]
    return min(.216*d,(1,1.63,2.28,1.98,2.85)[(index+mode+(t>0))%5])

def joinery(b,s,w,d,h,kind,index,oak):
    edge=w*.5
    widths=[opening(kind,index,s,t,d) for t in (-1,1)]
    y=.26*d
    for u,v in [(-d/2,-y-widths[0]),(-y+widths[0],y-widths[1]),(y+widths[1],d/2)]:
        b(s*1.75,(u+v)/2,0,.16,v-u,h,'ece2d1')
    for t,span in zip((-1,1),widths):
        center=t*y
        b(s*1.75,center,2.846,.204,2*span,h-2.846,'decfbe',True)
        b(s*1.75,center,2.769,.324,2*span+.147,.109,oak,False)
        for k in (-1,1):
            u=center+k*span
            b(s*1.75,u,.065,.264,.146,2.728,oak,False)
            b(s*1.75,u,2.619,.309,.214,.142,'c6a26b',False)
            if span>1.75:
                b(s*1.75,u,.071,.352,.358,.301,'353b40',False)
                for j in range(3):
                    b(s*1.75,u-k*(.085+j*.111),2.482+.094*j,.243,.21+j*.075,.096,oak,False)
    if not connected(kind,index,s):
        b(s*(edge+1.75)/2,0,0,edge-1.75,.18,h,'decfbe')
        return
    x=4.024 if kind=='villa' else 3.551
    r=1.033 if kind=='villa' else .932
    for lo,hi in ((1.75,x-r),(x+r,edge)):
        b(s*(lo+hi)*.5,0,0,hi-lo,.18,h,'decfbe')
    b(s*x,0,2.658,2*r,.189,h-2.658,'ece2d1')
    b(s*x,0,2.599,2*r+.14,.292,.082,oak,False)
    for i in (-1,1):
        b(s*(x+i*r),0,.074,.096,.277,2.532,oak,False)

def residential(cube,quad,m,w,d,h,kind,index):
    def b(x,y,z,a,t,k,c,hit=False):cube(m,x,y,3+z,a,t,k,c,hit)
    def cap(x,y,z,points,c,n=9):lathe(m,x,y,3+z,points,c,n)
    def top(x,y,z,a,t,c):
        quad(m,*[(x+i*a/2,y+j*t/2,z+3) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],c)
    villa=kind=='villa'
    holiday=kind=='club'
    s=1 if index%2 else -1
    y=d*.27
    x=s*(w/2-1.3)
    # Separate quilts, patterned bedside rug, blanket piping, adjustable blinds.
    accent=('476d77','bc7945','58694b','763e46','555f86')[index%5]
    top(x-s*1.592,y,.1,1.021,2.357,accent)
    for j in (-1,1):
        top(x-s*1.592,y+j*1.016,.116,.982,.051,CREAM)
        for i in range(5):top(x-s*1.592+(i-2)*.189,y+j*1.183,.111,.061,.151,CREAM)
        b(x+j*.422,y+.703,.796,.683,.311,.068,'ede0ce')
    # Kitchen on the other side of the hallway.
    k=-s*(w/2-1.3)
    b(k,y+.857,1.097,.438,.379,.311,'51575a')
    for sign in (-1,1):b(k+sign*.259,y+.857,1.307,.146,.06,.045,INK)
    cap(k,y+.857,1.415,[(.239,0),(.213,.049),(.056,.051),(.056,.101),(0,.103)],STEEL)
    # Bedroom en-suite only, never inside the island kitchen.
    if villa:
        b(s*3.194,1.894,.079,2.731,3.51,.022,'62829b')
        b(s*4.501,1.85,.144,.072,3.544,2.311,'62829b')
        b(s*3.973,2.928,.108,1.079,1.258,.207,'e0e0db',True)
        b(s*4.361,3.116,.311,.053,.047,1.958,STEEL)
        b(s*4.186,3.116,2.246,.404,.051,.045,STEEL)
        cap(s*4.0,3.116,2.163,[(0,0),(.154,.019),(.152,.049),(.032,.083)],STEEL)
        b(s*3.986,2.277,.312,1.139,.066,1.946,'97b2ba',True)
        b(s*3.986,2.275,2.26,1.166,.078,.046,STEEL)
        b(s*3.12,.424,.94,.053,.053,.293,STEEL)
        b(s*3.12,.553,1.2,.054,.291,.046,STEEL)
        for j in range(3):b(s*2.551,.47+j*.151,.881,.127,.115,.206+j*.053,(accent,CREAM,STEEL)[j])
        # Dressing rail and a framed mirror beside the study, clear of the arch.
        u=s*(w*.23+.89)
        for j in (-1,1):
            b(u+j*1.672,.206,1.01,.091,.11,1.915,LIGHT)
        # Library wall behind the dining area, or a stone hearth.
        fx=-s*(w*.5-2.893)
        if index%3==0:
            b(fx,.416,.083,3.19,.654,2.834,'353b40',True)
            b(fx,.768,.613,2.286,.07,1.002,INK)
            for j in range(13):b(fx+(j-6)*.159,.825,.669,.126,.089,.23+.17*(j%4),'e3934d' if j%2 else 'd66231')
            b(fx,.663,1.701,3.428,.663,.103,OAK)
        else:
            for j in range(4):
                z=.274+j*.516
                b(fx,.436,z,2.426,.57,.059,OAK,True)
                for i in range(7):
                    b(fx+(i-3)*.316,.445,z+.067,.276,.417,.316+.05*((i+j)%3),(accent,DARK,CREAM)[(i+j)%3])
    else:
        # In the living room the rear corner becomes an office, small drinks bar
        # or a built-in window seat, depending on the actual address template.
        u=s*(w/2-1.35)
        cy=-.741
        if holiday or index%3==2:
            b(u,cy,.081,1.754,.726,.914,OAK,True)
            b(u,cy,1.002,1.835,.797,.07,'ddd6cd')
            for j in range(3):
                cap(u+(j-1)*.36,cy,1.083,[(.083,0),(.083,.266),(.031,.34),(.031,.431),(0,.432)],('547976','995340','638552')[j])
            for i in (-1,1):
                b(u+.537*i,cy-.387,.207,.082,.031,.657,STEEL)
        elif index%3==0:
            b(u,cy,.075,1.863,.736,.414,DARK,True)
            for i in (-1,0,1):
                b(u+i*.599,cy,.494,.581,.697,.156,'c5ac92')
                b(u+i*.599,cy+.264,.651,.576,.166,.481,accent)
        else:
            b(u,cy,.81,1.788,.81,.085,OAK,True)
            for i in (-1,1):b(u+i*.745,cy,.075,.114,.654,.736,INK,True)
            computer(b,quad,m,u,cy+.046,.898,.767,index)
        # Fluted divider at the back of the day room.
        if index%2:
            for k in range(7):b(u+(k-3)*.214,-.267,1.253,.093,.096,1.848,OAK)
    # Reading nook, hall runner edging and wall-mounted hooks.
    for k in (-1,1):
        top(k*1.069,0,.114,.045,d*.741,accent)
        for j in range(6):top(k*.928,(j-2.5)*d*.118,.115,.198,.035,'d5bb92')
    b(0,d/2-.326,1.357,2.126,.169,1.342,DARK)
    b(0,d/2-.437,1.459,1.898,.071,1.136,'97b2ba')
    for j in range(3):b(-.674,d/2-.61,1.018+j*.089,.436,.324,.081,(accent,CREAM,OAK)[j])
    cap(.677,d/2-.574,1.014,[(.129,0),(.176,.22),(.079,.311),(.074,.401),(0,.414)],accent)


def exhibit(cube,quad,m,x,y,flip,color,tall):
    """Static dealer demonstrator, local nose facing -Y, no separate vehicle spawn."""
    def pt(u,v,z):return (x+flip*u,y+flip*v,z+3.162)
    def b(u,v,z,a,d,h,c):
        cube(m,*pt(u,v,z),a,d,h,c,False)
    def skin(points,c):quad(m,*[pt(*p) for p in points],c)
    # Each cross section carries sill, shoulder and roof control points.
    profiles=[(-2.26,.683,.721,.698,.785),(-2.047,.924,.884,.838,.961),
              (-.913,1.021,.972,.877,1.037),(-.284,1.023,1.013,.763,1.603 if tall else 1.446),
              (.931,1.012,1.042,.747,1.623 if tall else 1.455),(1.774,.979,1.037,.774,1.571 if tall else 1.078),
              (2.124,.867,.901,.763,1.127 if tall else .989),(2.201,.763,.757,.679,.843)]
    def curve(s,i):
        v,a,h,r,z=profiles[i]
        return [(s*(a-.094),v,.299),(s*a,v,.533),(s*a,v,h-.081),(s*(a-.043),v,h),
                (s*r,v,z-.052),(s*(r-.103),v,z),(0,v,z+.032)]
    for s in (-1,1):
        for i in range(len(profiles)-1):
            start,end=curve(s,i),curve(s,i+1)
            for j in range(6):
                c=INK if j==0 else '243946' if (j==3 and i in (2,3,4)) or (j>=4 and i in (2,5 if tall else 4)) else rgb(color,(.61,.78,1.01,.94,1.08,1.15)[j])
                strip=[start[j],end[j],end[j+1],start[j+1]]
                skin(strip if s>0 else strip[::-1],c)
        # Alloy wheels, dark rubber sidewalls, belt line, side mirrors.
        for v in (-1.399,1.389):
            def rim(j,r,dx):
                a=j*pi/9
                return (s*dx,v+r*cos(a),.397+r*sin(a))
            for j in range(18):
                for i0,i1,r0,r1,c in [(.858,1.044,.393,.393,'20262b'),(1.044,1.078,.393,.333,'2b3031'),(1.078,1.078,.333,.254,'1e2225'),(1.078,1.089,.254,.226,'bac0c0'),(1.089,1.089,.226,.068,STEEL if j%2 else '414646'),(1.089,1.096,.068,.012,STEEL)]:
                    sec=[rim(j,r0,i0),rim(j+1,r0,i0),rim(j+1,r1,i1),rim(j,r1,i1)]
                    skin(sec if s>0 else sec[::-1],c)
            for k in range(9):
                def lip(t,r):return (s*1.056,v+r*cos(t*pi/9),.397+r*sin(t*pi/9))
                points=[lip(k,.432),lip(k,.397),lip(k+1,.397),lip(k+1,.432)]
                skin(points if s<0 else points[::-1],INK)
        for v in (-.38,.919):b(s*.997,v,.876,.043,.237,.038,STEEL)
        # Belt trim, roof rails and an upright between the glass panels.
        b(s*.987,.113,.995,.038,2.013,.041,'bcc1bf')
        b(s*.967,0,.611,.054,1.986,.036,rgb(color,1.22))
        if tall:b(s*.657,.746,1.609,.074,1.796,.042,STEEL)
        skin([(s*1.025,.096,.998),(s*1.025,.238,.998),(s*.782,.238,1.578 if tall else 1.406),(s*.782,.096,1.578 if tall else 1.406)][::s],INK)
        b(s*1.057,-.591,1.054,.314,.187,.118,color)
        b(s*.965,.213,1.051,.088,.091,.263,INK)
        b(s*.932,-2.041,.833,.057,.233,.083,LIGHT)
        b(s*.574,-2.188,.703,.437,.158,.116,LIGHT)
        b(s*.557,2.154,.676,.503,.142,.156,'a3302d')
        b(s*.941,0,.304,.085,2.176,.085,STEEL)
    for i in (0,-1):
        l,r=curve(-1,i),curve(1,i)
        for j in range(5):
            patch=[l[j],r[j],r[j+1],l[j+1]]
            skin(patch if i==0 else patch[::-1],color if j>0 else INK)
    # Segmented front apron with side inlets.
    for s in (-1,1):
        b(s*.721,-2.201,.429,.297,.103,.175,INK)
        b(s*.729,-2.262,.519,.248,.019,.047,LIGHT)
        b(s*.46,-2.252,.714,.151,.038,.106,'cfdde3')
    b(0,-2.275,.439,1.242,.096,.262,INK)
    for k in range(3):b(0,-2.334,.469+k*.081,1.128,.021,.025,STEEL)
    for v in (-2.368,2.224):b(0,v,.429,.491,.037,.146,'deded9')
    cube(m,x,y,3.164,2.084,4.504,1.018,None,True)
    cube(m,x,y+.322*flip,4.174,1.623,2.734 if tall else 2.182,.528 if tall else .384,None,True)

def commercial(cube,quad,m,w,d,h,kind,seed):
    def b(x,y,z,u,v,t,c,solid=False):cube(m,x,y,z+3,u,v,t,c,solid)
    def p(x,y,z,u,t,c):quad(m,(x-u/2,y,z+3),(x+u/2,y,z+3),(x+u/2,y,z+3+t),(x-u/2,y,z+3+t),c)
    if kind=='showroom':
        for s in (-1,1):
            for j in (-1,1):
                x,y=s*w*.23,j*d*.27
                if j<0:
                    exhibit(cube,quad,m,x,y,1,('ad3b32' if w>28 else 'c8c6bf') if s<0 else ('405d79' if w>28 else '3f4848'),s>0)
                    b(x+1.526*s,y-1.664,.161,.323,.424,.91,INK,True)
                    b(x+1.526*s,y-1.664,1.073,.491,.444,.469,STEEL)
                    for k in range(4):p(x+1.526*s,y-1.909,1.129+k*.081,.324-.05*(k%2),.041,INK)
                else:
                    # Rear delivery bay and presentation wall stay free for real vehicles.
                    b(x,y+2.776,.15,4.112,.193,2.753,'849591',True)
                    for i in range(-6,7):p(x+.294*i,y+2.649,.248,.103,2.545,'485662')
                    p(x,y+2.608,1.21,3.91,.069,LIGHT)
            # Paint chips and wheel samples at the outside counter.
            for i in range(6):
                b(s*(w/2-1.302),-d*.27-1.01+i*.38,1.231,.781,.312,.048,
                  ('294967','853529','cee2dc','47474a','b89a68','719583')[i])
            # Sales counter, three recessed fronts and a pair of upholstery swatches.
            u=s*(w/2-1.3)
            for j in (-1,0,1):
                cy=-d*.27+j*.93
                b(u-s*.665,cy,.205,.054,.878,.821,'485662')
                b(u-s*.712,cy,.898,.051,.328,.032,STEEL)
                b(u-s*.704,cy,.281,.027,.78,.021,'a7afa9')
            for j in (-1,1):
                for i in range(4):
                    b(u-s*.512,-d*.27+.714*j+i*.062,1.239+i*.019,.181,.273,.022,
                      (INK,'a77852','d1c7bc','785350')[i])
        for k in range(-4,5):
            b(k*.873,d/2-.45,.107,.584,.36,3.839,'353b40')
            p(k*.873,d/2-.667,.681,.072,2.852,LIGHT)
        return
    # Packing office in place of the back rack bay on the selected side.
    s=1 if seed%2 else -1
    x=s*(8.176 if w>28 else 7.128)
    rear=d*.5-.429
    front=d*.126
    a=4.742 if w>28 else 3.754
    y=(front+rear)/2
    for k in (-1,1):
        b(x+k*a,y,.074,.147,rear-front,3.452,'79868e',True)
        b(x+k*(a*.5+.585),front,.074,a-1.17,.161,3.447,'849591',True)
        for j in range(3):
            u=x+k*(1.199+(j+.5)*(a-1.262)/3)
            p(u,front-.106,1.231,(a-1.399)/3,1.412,'427188')
        b(x+1.139*k,front,.074,.143,.243,2.721,'c27031',True)
    b(x,front,2.797,2.319,.183,.716,INK,True)
    b(x,front,3.572,a*2+.274,.404,.115,'d28434')
    b(x,y,3.51,2*a,rear-front,.15,'79868e')
    b(x,y,3.396,2.364,.442,.108,LIGHT)
    b(x,y,.078,2*a,rear-front,.031,'e0e0db')
    for k in (-1,1):
        u=x+k*(a-.977)
        if k>0:
            b(u,y,.109,1.241,3.874,.856,'bb965f',True)
            b(u,y,.975,1.382,4.068,.084,STEEL)
            for j in range(4):
                b(u,y-1.477+j*.97,1.061,.816,.768,.591,'ad8352')
                cy=y-1.477+j*.97
                b(u,cy,1.655,.089,.769,.019,'c8ab79')
                b(u,cy-.391,1.543,.089,.019,.115,'c8ab79')
                for n in range(9):
                    p(u-.137+.029*n,cy-.417,1.299,.019 if n%3 else .011,.081,INK)
                p(u+.112,cy-.416,1.401,.118,.017,'925a31')
                p(u,y-1.876+j*.97,1.268,.395,.171,CREAM)
        else:
            b(u,y,.109,1.212,2.719,.806,OAK,True)
            b(u,y,.921,1.289,2.816,.082,'ddd6cd')
            computer(b,quad,m,u,y,1.004,.804,seed+1)
    for j in range(5):p(x,front-.112,2.939+j*.091,1.643-j*.079,.046,'d8b78c')


def recreation(cube,quad,m,w,d,h,seed):
    """Four villa activity zones, each with the same clear circulation setback."""
    side=1 if seed%2 else -1
    x=side*w*.314
    y=-2.342
    theme=(seed//2)%4
    def box(u,v,z,b,t,k,c,solid=False):
        cube(m,x+u,y+v,3+z,b,t,k,c,solid)
    def turn(u,v,z,profile,c,n=10):
        lathe(m,x+u,y+v,3+z,profile,c,n)
    def front(u,v,z,b,t,c):
        quad(m,*[(x+u+a,y+v,3+z+r) for a,r in ((-b/2,0),(b/2,0),(b/2,t),(-b/2,t))],c)
    brass='c8a272'
    box(0,0,.084,5.273,3.501,.019,'34353a')
    for s in (-1,1):
        box(0,s*1.641,.106,5.084,.041,.013,brass)
        box(s*2.535,0,.106,.041,3.294,.013,brass)
    if theme==0:
        for s in (-1,1):
            box(s*1.36,0,.108,.327,1.318,.648,DARK,True)
            box(s*1.36,0,.123,.386,1.418,.073,brass)
        box(0,0,.736,3.91,2.013,.219,DARK,True)
        box(0,0,.958,3.674,1.78,.03,'386945')
        for i in (-1,0,1):
            for j in (-1,1):turn(i*1.791,j*.846,.991,[(.101,0),(0,.012)],INK,8)
            box(i*1.107,0,2.69,.044,.045,h-2.688,brass)
            turn(i*1.107,0,2.434,[(0,0),(.296,0),(.184,.203),(.042,.289)],'36635a',10)
        for j in range(7):
            turn((j-3)*.36,.471*sin(j*2.71),.99,[(.015,0),(.069,.05),(.067,.097),(0,.146)],
                 ('dddad2','ad3f41','d5a139','406288')[j%4],8)
    elif theme==1:
        # Upright piano. Black keys sit in groups of two and three.
        box(0,.762,.102,2.916,1.04,1.921,'242126',True)
        box(0,.774,2.023,3.019,1.089,.086,'3f3735')
        box(0,.042,.846,2.938,.56,.224,'31292b',True)
        for k in range(35):
            u=(k-17)*.076
            box(u,.018,1.072,.071,.47,.041,'f3edcf')
            if k%7 in (0,1,3,4,5):box(u+.039,.131,1.112,.045,.268,.041,INK)
        box(0,.206,1.278,1.078,.09,.051,brass)
        for s in (-1,1):
            box(s*.212,.189,1.317,.401,.033,.517,CREAM)
            for j in range(8):front(s*.212,.15,1.397+j*.047,.331,.016,INK)
            box(s*1.337,.039,.109,.105,.149,.759,brass)
        box(0,-.983,.562,1.231,.712,.177,'865353',True)
        for u in (-.468,.468):
            for v in (-1.22,-.741):box(u,v,.108,.074,.079,.469,DARK,True)
    elif theme==2:
        box(0,1.314,.11,4.837,.666,2.933,DARK,True)
        for k in range(5):
            z=.311+k*.503
            box(0,1.144,z,4.794,.603,.065,OAK)
            for j in range(19):
                u=(j-9)*.242
                c=('507374','8e443a','ba8f65','534e50','c5b79d')[(k*3+j)%5]
                ht=.268+(j+2*k)%4*.046
                front(u,.907,z+.07,.222,ht,c)
                front(u,.893,z+.103,.167,.023,brass)
        for u in (-2.24,0,2.24):box(u,1.167,.155,.073,.703,2.79,OAK)
        box(0,-.646,.118,2.794,.866,.389,DARK,True)
        for i in range(3):box((i-1)*.907,-.646,.511,.876,.84,.223,'c5ac92')
        for j in range(2):box(0,-.671,.735+j*.059,.472,.322,.059,('761e21',OAK)[j])
    else:
        box(0,.214,.106,3.929,.903,1.026,DARK,True)
        box(0,.25,1.138,4.113,1.048,.122,'ddd6cd',True)
        for k in range(23):front((k-11)*.163,-.263,.261,.067,.749,brass)
        front(0,-.278,1.022,3.809,.052,LIGHT)
        for i in (-1,0,1):
            turn(i*1.196,-.978,.106,[(.313,0),(.293,.063),(.047,.124),(.047,.61)],STEEL,9)
            turn(i*1.196,-.978,.711,[(.338,0),(.376,.061),(.339,.147),(0,.147)],'865353',10)
            box(i*1.196,-.978,.111,.538,.546,.749,None,True)
            turn(i*1.286,.489,1.266,[(.101,0),(.098,.349),(.043,.415),(.041,.533),(0,.536)],('365b4f','8f664b','57848c')[i],8)

def upholstery(m,quad,x,y,s,accent):
    # Bevelled upholstered pads, with an inset seam and a gently reclining back.
    def pad(cx,cy,z,a,b,h,color,tilt):
        prev=None
        for dz,r in [(0,.038),(.034,0),(h-.036,0),(h,.036)]:
            u,v=a/2-r,b/2-r
            ring=[(cx+i+s*tilt*dz,cy+j,3+z+dz) for i,j in
                  [(-u+.041,-v),(u-.041,-v),(u,-v+.041),(u,v-.041),
                   (u-.041,v),(-u+.041,v),(-u,v-.041),(-u,-v+.041)]]
            if prev:
                for i in range(8):
                    quad(m,prev[i-1],prev[i],ring[i],ring[i-1],color)
            prev=ring
        for i in (1,3,5):quad(m,ring[0],ring[i],ring[i+1],ring[i+2],color)
    for j in (-1,0,1):
        pad(x-s*.106,y+j*.756,.522,.812,.742,.139,'c5ac92',0)
        pad(x+s*.172,y+j*.756,.646,.248,.74,.492,accent,.194)
    for j in (-1,1):
        pad(x-s*.068,y+j*.973,.647,.276,.338,.343,'95664b',.173)

def salon_wall(cube,quad,m,w,d,h,s,seed):
    # Framed layered mountain print on the closed lounge partition.
    if seed%2:return  # Slatted office backdrop occupies this wall.
    x=s*(w/2-1.64)
    def panel(u,y,z,a,t,k,c):cube(m,x+u,y,3+z,a,t,k,c,False)
    def paint(points,c,y):
        quad(m,*[(x+u,y,3+z) for u,z in points],c)
    panel(0,-.151,1.627,2.34,.081,1.327,DARK)
    panel(0,-.197,1.686,2.22,.015,1.209,CREAM)
    sky,far,near=[('a6c6ce','6a888c','344d54'),('e4b58f','a16954','593d40'),
                  ('d5c9b2','778879','344f43')][seed%3]
    paint([(-1,1.79),(1,1.79),(1,2.79),(-1,2.79)],sky,-.211)
    for layer,col in enumerate((far,near)):
        peaks=[2.124+.209*sin(i*2.42+seed+layer)-.116*layer for i in range(9)]
        for i in range(8):
            u=-1+i*.25
            paint([(u,1.79),(u+.25,1.79),(u+.25,peaks[i+1]),(u,peaks[i])],col,-.218-layer*.007)
    panel(0,-.244,3.046,.867,.094,.047,'be9153')
    panel(0,-.244,3.034,.79,.075,.013,LIGHT)
    for j in (-1,1):panel(j*.318,-.17,3.039,.029,.16,.032,DARK)


def computer(box,quad,m,x,y,z,w,mode):
    from workstation import workstation
    def surface(points,color):
        quad(m,*[(i,j,k+3) for i,j,k in points],color)
    workstation(box,surface,x,y,z,w,mode)
