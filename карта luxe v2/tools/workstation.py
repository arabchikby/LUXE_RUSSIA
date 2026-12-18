"""Desk peripherals in room coordinates. The seated user looks towards +Y."""
from math import sin,cos,pi

def workstation(box,quad,x,y,z,w,mode,compact=False,keys=0):
    ink='161b24'
    metal='636e78'
    def block(a,b,c,d,e,f,color):
        box(x+a,y+b,z+c,d,e,f,color)
    def face(a,b,c,d,color,depth=-.035):
        quad([(x+a+i,y+depth,z+b+j) for i,j in [(0,0),(c,0),(c,d),(0,d)]],color)
    def flat(a,b,c,d,h,color):
        quad([(x+a+i,y+b+j,z+h) for i,j in [(0,0),(c,0),(c,d),(0,d)]],color)
    block(0,.021,.003,.298,.183,.018,metal)
    block(0,.048,.021,.068,.052,.297,metal)
    block(0,0,.166,w,.046,w*.566+.034,ink)
    if not compact:block(0,.03,.239,w*.49,.038,.194,'29333c')
    if not compact:face(-.025,.175,.05,.009,'b5c2c8')
    face(w*.435,.176,.014,.008,'69d6ae')
    # Active application and a separate narrow bezel. Avoid coplanar surfaces
    # after RenderWare coordinate quantization (1/128 m).
    def ui(a,b,c,d,color,layer=1):
        face(w*(a-.48),.195+w*b,w*c,w*d,color,-.034-layer*.011)
    accent=('50c0bb','e49a55','619bde','82bf86')[mode%4]
    ui(0,0,.96,.54,'182f43',0)
    ui(.015,.477,.93,.045,'396079')
    ui(.04,.49,.084,.019,accent,2)
    ui(.184,.033,.75,.42,'223e56')
    for i in range(3):ui(.035,.392-i*.077,.108,.026,accent if i==mode%3 else '778b9b')
    if mode%3==0:
        for i,k in enumerate([.121,.208,.158,.269,.224,.308]):
            ui(.228+.112*i,.074,.073,k,accent if i%2 else '87b5cc',2)
    elif mode%3==1:
        for i in range(4):
            ui(.219,.353-i*.083,.26+.062*(i%3),.027,'9fc2d2',2)
            ui(.798,.353-i*.083,.086,.031,accent,2)
    else:
        for i in range(4):
            ui(.22+.35*(i%2),.064+.186*(i//2),.32,.162,('435f76','335669')[i%2],2)
            ui(.238+.35*(i%2),.082+.186*(i//2),.066,.016,accent,3)
    if keys is None:return
    x+=keys
    block(-.047,-.268,.003,.484,.166,.021,ink)
    # Key islands retain gaps at distance. Wider space bar on the bottom row.
    for row in range(4):
        for i in range(3 if compact else 12):
            span=.114 if compact else .029
            step=.126 if compact else .031
            if not compact and row==0 and 3<i<8:continue
            flat(-.277+i*step,-.339+row*.038,.15 if not compact and row==0 and i==3 else span,.029,.033,'48505c' if row else '616874')
        flat(.116,-.339+row*.038,.062,.029,.033,metal)
    flat(.214,-.373,.211,.231,.006,'2e3942')
    def ring(a,b,h):
        return [(x+.316+a*cos(i*pi/4),y-.263+b*sin(i*pi/4),z+h) for i in range(8)]
    bottom,top=ring(.048,.077,.009),ring(.031,.058,.055)
    for i in range(8):quad([bottom[i-1],bottom[i],top[i],top[i-1]],'454f5a')
    for i in (1,3,5):quad([top[0],top[i],top[i+1],top[i+2]],metal)
    flat(.308,-.252,.016,.04,.065,ink)

    if not compact:
        # Small-form workstation with a perforated intake, ports and power LED.
        block(-.536,.005,.002,.189,.328,.382,'222830')
        block(-.536,-.166,.021,.168,.018,.343,'313942')
        for i in range(9):
            face(-.603,.043+.024*i,.135,.012,'10151a',-.185)
        for i in range(2):face(-.603+i*.043,.311,.031,.015,'0d141e',-.185)
        face(-.484,.308,.021,.021,'60cecd',-.185)
        # Coiled power lead and a small speaker with two circular drivers.
        block(.519,.021,.003,.136,.132,.224,ink)
        for center,r in [(.079,.047),(.172,.027)]:
            for i in range(8):
                a,b=i*pi/4,(i+1)*pi/4
                quad([(x+.519+cos(t)*k,y-.056,z+center+sin(t)*k)
                      for t,k in [(a,r),(b,r),(b,r*.43),(a,r*.43)]],metal)
        for i in range(7):
            def lead(j,v):
                return (x-.465+j*.064,y+.134+.046*sin(j*.75)+v,z+.012)
            quad([lead(i,0),lead(i+1,0),lead(i+1,.013),lead(i,.013)],ink)
