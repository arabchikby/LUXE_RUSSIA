"""Architectural details in local metres. Front is -Y, ground is Z=3."""
from math import cos,sin,pi,hypot
from random import Random
from shapely import LineString,union_all,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from materials import rgb
from architecture import lathe

# Centre lines of a compact, original wayfinding alphabet. Curved bowls use
# circular samples, joined strokes share the same edge on the finished sign.
def arc(x,y,r,a,b,sy=1):
    return [(x+r*cos(t),y+sy*r*sin(t)) for t in (a+(b-a)*i/10 for i in range(11))]

B=[(0,6),(2.35,6)]+arc(2.35,4.5,1.5,pi/2,-pi/2)[1:]+[(0,3)]
D=[(0,3),(2.45,3)]+arc(2.45,1.5,1.5,pi/2,-pi/2)[1:]+[(0,0)]
A={
 'А':[[(0,0),(2,6),(4,0)],[(.79,2),(3.21,2)]],
 'Б':[[(3.69,6),(0,6),(0,0)],D],
 'В':[[(0,0),(0,6)],B,D],
 'Г':[[(0,0),(0,6),(3.54,6)]],
 'Д':[[(0,-.96),(0,.15),(4.75,.15),(4.75,-.96)],[(.4,.15),(1.02,1.87),(1.28,6),(3.96,6),(3.96,.15)]],
 'И':[[(0,6),(0,0),(4,6),(4,0)]],
 'К':[[(0,0),(0,6)],[(0,2.05),(3.64,6)],[(1.51,3.65),(3.94,0)]],
 'Л':[[(0,0),(.37,.03),(.85,.5),(1.09,1.73),(1.24,6),(4,6),(4,0)]],
 'М':[[(0,0),(0,6),(2.48,.53),(4.96,6),(4.96,0)]],
 'Н':[[(0,0),(0,6)],[(4,0),(4,6)],[(0,3.18),(4,3.18)]],
 'О':[arc(2.14,4.06,2.14,0,pi,.96)+arc(2.14,1.94,2.14,pi,2*pi,.96)+[(4.28,4.06)]],
 'П':[[(0,0),(0,6),(4,6),(4,0)]],
 'Р':[[(0,0),(0,6)],B],
 'С':[arc(2.15,4.06,2.15,.37,pi,.96)+arc(2.15,1.94,2.15,pi,2*pi-.37,.96)],
 'Т':[[(0,6),(4.3,6)],[(2.15,6),(2.15,0)]],
 'Ц':[[(0,6),(0,.08),(4.72,.08),(4.72,-.96)],[(3.87,6),(3.87,.08)]],
 'Ч':[[(0,6),(0,4.02),(.15,3.28),(.63,2.84),(1.28,2.68),(2.41,2.68),(4,3.03)],[(4,6),(4,0)]],
 'Ь':[[(0,6),(0,0)],D],
 'Э':[arc(1.78,4.06,2.15,pi-.37,0,.96)+arc(1.78,1.94,2.15,0,.37-pi,.96),[(1.46,3.07),(3.87,3.07)]],
 'Я':[[(4,0),(4,6)],[(4-x,y) for x,y in B],[(.15,0),(2,3)]]
}
A.update({
 'Ы':[[(0,6),(0,0)],D,[(5.94,0),(5.94,6)]],
 'Ф':[arc(2.82,3,2.82,0,2*pi,.73),[(2.82,0),(2.82,6)]],
 'З':[[(0,5.46),(.81,6),(2.14,6)]+arc(2.14,4.5,1.5,pi/2,-pi/2)[1:]+arc(2.14,1.5,1.5,pi/2,-pi/2)[1:]+[(.75,0),(0,.49)],[(1.29,3),(2.2,3)]],
 'Е':[[(3.8,6),(0,6),(0,0),(3.8,0)],[(0,3),(3.31,3)]],
 'У':[[(0,6),(1.98,1.98)],[(4.1,6),(1.66,.58),(1.1,0),(.2,0)]],
 'Х':[[(0,0),(4,6)],[(4,0),(0,6)]],
 '-':[[(0,2.69),(2.41,2.69)]]
})
def sign(m,quad,text,x,y,z,unit,color):
    text=text.strip()
    shapes=[union_all([LineString(t).buffer(.54,quad_segs=2,cap_style=3,join_style=2,mitre_limit=1.55)
                      for t in A[ch if ch!=' ' else '-']]).simplify(.028) for ch in text]
    gap=1.26
    left=x-(sum(g.bounds[2]-g.bounds[0]+gap for g in shapes)-gap)*unit/2
    for ch,g in zip(text,shapes):
        if ch==' ':
            left+=(g.bounds[2]-g.bounds[0]+gap)*unit
            continue
        def pos(q,dy=0):
            return (left+unit*(q[0]-g.bounds[0]),y+dy,z+unit*q[1])
        for t in constrained_delaunay_triangles(g).geoms:
            m.append((tuple(pos(q) for q in list(orient(t).exterior.coords)[:3]),rgb(color),None))
        for line in [ring for part in getattr(g,'geoms',[g]) for ring in (part.exterior,*part.interiors)]:
            for a,b in zip(line.coords,line.coords[1:]):
                quad(m,pos(a),pos(b),pos(b,.065),pos(a,.065),'77776e')
        left+=unit*(g.bounds[2]-g.bounds[0]+gap)

def elevation(m,quad,p,plane,role,w,H,accent):
    # Downpipes, parapet flashing, service entries and HVAC louvres.
    for s in (-1,1):
        x=s*(w/2-.22)
        lathe(m,x,10.23,3,[(.11,0),(.11,H+.25)],'70777b',8)
        for j in range(2,int(H),3):
            p(x,10.16,j,.29,.44,.074,'444c50')
        p(s*(w/2-.1),0,H+.39,.29,20.45,.4,'636b75')
        p(s*(w/2-.1),0,H+.79,.39,20.52,.085,'a2a6a4')
        p(0,10.09*s,H+.39,w,.23,.41,'636b75')
        p(s*w*.285,2,H+1.81,4.63,3.64,.13,'474844')
        for j in range(6):p(s*w*.285,.27,H+.69+j*.16,3.92,.11,.064,'3d464e')
        for j in range(5):
            for k in range(round((H-1.15)/3.65)):
                p(s*(w/2+.11),(j-2)*3.64,1.12+3.65*k,.39,2.38,.14,'bfc5c5')
    p(0,10.15,0,3,.31,2.9,'353b40')
    for s in (-1,1):p(s*.63,10.33,.07,1.21,.09,2.59,'79868e')
    p(0,10.8,2.93,4.29,2.07,.16,'474844',True)
    # Top-lit soffit with warm timber baffles.
    for i in range(-9,10):
        p(i*.58,-13.08,3.48,.16,4.92,.115,'80553f' if role in ('bank','city','press') else 'b8b9b4')
    for s in (-1,1):
        for k in range(3):p(s*3.28,-11.83-k*1.36,3.42,.48,.45,.072,'ffedc6')
        p(s*3.66,-10.91,1.05,1.18,.13,1.42,'363e43')
        p(s*3.66,-10.996,1.12,1.05,.08,1.28,'e9e6d8')
        p(s*3.66,-11.045,2.14,1.05,.039,.25,accent)
        for k in range(5):p(s*3.66,-11.05,1.34+.14*k,.78-k%3*.09,.041,.035,'4d5356')
        # Low bollard lights sit outside the reserved central path.
        for k in range(3):
            x=s*2.92
            y=-17.51+1.38*k
            lathe(m,x,y,3.048,[(.157,0),(.157,.09),(.108,.12),(.108,.74),(.136,.76),(.136,.8),(0,.8)],'34434a',8)
            lathe(m,x,y,3.67,[(.11,0),(.11,.091)],'fff0c1',8)
    if role=='city':
        # A recessed clock, concentric cast surrounds and twelve hour marks.
        for r,y,c in [(1.29,-14.24,'a68a57'),(1.18,-14.27,'34414c'),(1.05,-14.31,'f3ecdd')]:
            for j in range(24):
                def v(i):
                    t=i*pi/12
                    return (r*cos(t),y,H+4.89+r*sin(t))
                m.append((((0,y,H+4.89),v(j),v(j+1)),rgb(c),None))
        def hand(t,r0,r1,r,c):
            a,b=cos(t),sin(t)
            def point(k,u):return (k*a-b*u,-14.37,H+4.89+k*b+a*u)
            quad(m,point(r0,-r),point(r1,-r),point(r1,r),point(r0,r),c)
        for j in range(12):hand(j*pi/6,.82,1,.036,'574a3c')
        hand(2.48,-.12,.58,.074,'27343e')
        hand(.63,0,.77,.047,'27343e')
        for j in range(-20,21):p(j*.98,-14.08,H-.37,.42,.29,.27,'efe9d6')
        for s in (-1,1):
            for j in range(7):
                p(s*(w/2-1),-10.48,.74+j*1.5,1.78,.65,1.43,'d6ccba')
    if role in ('rescue','press'):
        x=-w*.34
        p(x,0,H+5.9,6.54,6.74,.24,'34434a',True)
        p(x,0,H+6.14,6.18,6.49,.14,'b7b8ad')
        for k in range(-2,3):
            p(x+k*.95,-3.38,H+3.18,.085,.12,1.58,'e3ded1')
        for j in (-1,1):
            p(x+j*2.92,0,H+3.23,.16,5.9,1.48,'55707b')
        if role=='rescue':
            p(x,-3.17,H+.42,5.96,.25,2.53,'bb5b39')
            for j in range(4):p(x,-3.38,H+.78+.51*j,3.05,.22,.18,'303a44')
            for s in (-1,1):
                for j in range(2):
                    u=s*(9.62+7.95*j)
                    for side in (-1,1):
                        p(u+side*3.63,-10.95,0,.32,.44,4.19,'9d261c')
                    for k in range(6):p(u,-10.81,.14+k*.31,6.93,.06,.21,'ab342b')
                    p(u,-10.84,2.95,6.93,.06,1.16,'b73022')
                    p(u,-10.84,2.82,6.93,.06,.11,'f6eee1')
                    for k in range(3):p(u,-10.93,3.12+.32*k,6.9,.05,.045,'911f1b')
        else:
            # Vertical broadcast mast with triangular cross-bracing.
            for k in range(7):
                for side in (-1,1):
                    a=x+side*.82
                    b=x-side*.82
                    z=H+9.29+k*1.92
                    quad(m,(a,-.28,z),(a+.115,-.28,z),(b+.115,-.28,z+1.92),(b,-.28,z+1.92),'e8e2d6')
            for s in (-1,1):p(x+s*.82,0,H+6.28,.117,.28,13.44,'aa4239')


def forecourt(m,quad,p,flat,role,accent,garage):
    # Paired verges mark the two driveways, leaving a 4.65 m pedestrian approach.
    rng=Random(484+sum(map(ord,role)))
    def plant(x,y,z,w,h,colors):
        for i in range(3):
            t=i*pi/3+rng.random()*.26
            u,v=w*.5*cos(t),w*.5*sin(t)
            pts=[(x-u,y-v,z),(x+u,y+v,z),(x+u,y+v,z+h),(x-u,y-v,z+h)]
            col=rng.choice(colors)
            quad(m,*pts,col)
            quad(m,*reversed(pts),col)
    for s in (-1,1):
        for start,end in ((2.46,11.35),(18.75,24.12)):
            mid=s*(start+end)*.5
            length=end-start
            p(mid,-33.1,.07,length,.18,.108,'b7b8ad')
            for x in (start,end):p(s*x,-35.58,.045,.18,5.03,.14,'b7b8ad')
            for j in range(int(length*3)):
                x=s*rng.uniform(start+.28,end-.28)
                y=rng.uniform(-35.1,-33.54)
                plant(x,y,3.003,.66,rng.uniform(.28,.56),['a9d578','c8d78a'])
        # Old brick tree pits along the edge of each lot.
        for k in range(2):
            x,y=s*21.6,-30.14+9.82*k
            p(x,y,.077,2.16,2.14,.052,'544534')
            for i in (-1,1):
                p(x+i*1.04,y,.08,.12,2.16,.134,'808388')
                p(x,y+i*1.04,.08,2.16,.12,.134,'808388')
            p(x,y,.14,.32,.32,2.51,None,True)
            h=rng.uniform(4.81,6.09)
            lathe(m,x,y,3.13,[(.27,0),(.15,.59),(.106,h*.58),(.045,h*.87)],'72563b',8)
            for j in range(7):
                a=j*2.4
                r=1.12 if j<6 else .05
                plant(x+cos(a)*r,y+sin(a)*r,3+h*(.4+.047*j),3.16,3.54,
                      ['95b66d','758e5a','b3cc89','9bc384'])
            for j in range(6):plant(x+.75*cos(j),y+.75*sin(j),3.14,1.04,.62,['b3cc89','9bc384'])
        # Benches outside the parking envelope.
        x=s*20.14
        y=-22.68
        for j in (-1,1):
            p(x,y+j*.81,.07,.62,.11,.39,'363d42',True)
            p(x+s*.27,y+j*.81,.39,.084,.1,.68,'363d42')
        for j in range(4):
            p(x+s*(j-1.5)*.147,y,.46,.137,2.06,.084,'905c3a',j in (0,3))
            p(x+s*.31,y,.63+.13*j,.076,2.06,.105,'a97c52')
        for j in range(2 if garage else 4):
            x=s*(6.99+j*3.17)
            p(x,-19.92,.074,1.63,.19,.137,'363d42')
            for u in (-1,1):p(x+u*.48,-19.92,.085,.21,.204,.135,'d6aa48')
        # Drain gratings and kerb returns.
        for j in range(2):
            x=s*(11.05+j*7.95)
            flat(x,-32.43,.69,.85,3.087,'3b3a37')
            for k in range(7):flat(x,-32.73+k*.1,.6,.043,3.103,'696865')
        if not garage:
            for x in (6,13,20):
                for j in range(9):
                    plant(s*(x+.48*(j-4)),-17.45,3.61,1.15,rng.uniform(.76,1.21),
                          ['b3cc89','86ad6d','9bc384'])
    flat(0,-12.46,4.85,2.6,3.085,'34353a')
    for i in range(-2,3):p(i*.88,-15.24,.056,.83,.4,.035,'c8a254')
