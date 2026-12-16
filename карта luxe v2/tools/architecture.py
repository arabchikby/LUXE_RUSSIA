"""Detailed assemblies in local building space, with static lighting in DFF prelight."""
from math import cos,sin,exp,pi,ceil,hypot
from functools import lru_cache
from materials import rgb

def lathe(m,x,y,z,profile,c,sides=10):
    # A short stack of conical frusta. All radii and heights are in metres.
    for j in range(sides):
        a,b=2*pi*j/sides,2*pi*(j+1)/sides
        def pt(t,r,h):return x+r*cos(t),y+r*sin(t),z+h
        for i,((r,h),(s,k)) in enumerate(zip(profile,profile[1:])):
            col=rgb(c,.86+.13*cos(a+.85) if s else 1)
            p,q,u,v=pt(a,r,h),pt(b,r,h),pt(b,s,k),pt(a,s,k)
            if r:m.append(((p,q,u),col,None))
            if s:m.append(((p,u,v),col,None))

def fittings(m,w,d,h,kind,seed,cube,quad):
    def part(x,y,z,b,t,k,c,hit=False):
        cube(m,x,y,z+3,b,t,k,c,hit)
    def pot(x,y,z,scale=1):
        def lat(p,c):lathe(m,x,y,z+3,[(r*scale,t*scale) for r,t in p],c,8)
        lat([(.15,0),(.22,.37),(.24,.38),(.24,.43),(0,.43)],'d2bc9c')
        for i in range(12):
            a=i*2.4
            r=scale*(.29+.033*(i%4))
            height=scale*(.66+i*.078)
            u,v=r*cos(a),r*sin(a)
            z0=3+z+scale*.42
            pts=[(x,y,z0),(x+.55*u-.23*v,y+.55*v+.23*u,z0+height*.52),
                 (x+u,y+v,z0+height*.71),(x+.55*u+.23*v,y+.55*v-.23*u,z0+height*.52)]
            for ring in [pts,pts[::-1]]:quad(m,*ring,['36583b','68844a','748e57'][i%3])
    def pad(x,y,z,wide,deep,high,fabric):
        # Inset top and softened corners on upholstered surfaces.
        a,b=wide/2,deep/2
        k=min(.085,a*.32,b*.32,high*.38)
        def loop(r,h0):
            return [(x+u,y+v,z+3+h0) for u,v in [(-a+k,-b+r),(a-k,-b+r),
                (a-r,-b+k),(a-r,b-k),(a-k,b-r),(-a+k,b-r),(-a+r,b-k),(-a+r,-b+k)]]
        lower,mid,upper=loop(0,0),loop(0,high-k),loop(.77*k,high)
        for i in range(8):
            quad(m,lower[i-1],lower[i],mid[i],mid[i-1],rgb(fabric,.73+.09*cos(i)))
            quad(m,mid[i-1],mid[i],upper[i],upper[i-1],rgb(fabric,.94))
            m.append(((upper[i-1],upper[i],(x,y,z+3+high+.016)),rgb(fabric),None))
    def pendant(x,y,base,r):
        part(x,y,base+.25,.036,.036,h-base-.25,'292824')
        lathe(m,x,y,3+base,[(r,0),(r*.86,.12),(r*.29,.25),(r*.28,.32),(0,.32)],'a68054')
        lathe(m,x,y,3+base,[(0,-.055),(r*.87,0)],'fff2c6')
    if kind in ('warehouse','showroom'):
        store=kind=='warehouse'
        for s in [-1,1]:
            for t in [-1,1]:
                y=t*d*.27
                if store:
                    for j in range(3):
                        x=s*(4+3*j)
                        for v in (-1,1):
                            for u in (-1,1):
                                part(x+u*.75,y+v*d*.151,.08,.09,.1,3.55,'354968')
                            for k in (.11,1.27,2.53,3.53):
                                part(x+v*.75,y,k,.1,d*.308,.105,'ca7131')
                            part(x+v*.76,y,1.4,.06,.71,.24,'e5dec7')
                        for k in range(-2,3):
                            part(x,y+k*d*.061,.16,1.49,.048,1.16,'8f6a44')
                    part(s*2.06,y,.086,.14,d*.43,.012,'dfb43b')
                else:
                    x=s*w*.23
                    for r in [1.25,1.49]:
                        lathe(m,x,y,3.14,[(r,.03),(r-.06,.03)],'f3d195',24)
                    for v in (-1,1):
                        part(x+v*1.8,y-.15,.24,.043,.07,3.21,'e6d2a0')
                    part(x,y,3.6,3.52,.14,.035,'fff3c9')
                    pot(s*(w/2-1.13),t*(d/2-1.36),.08,1.48)
                for j in range(-2,3):
                    part(s*w*.25,y+j*1.83,h-.21,w*.42,.115,.2,'48505a')
                    part(s*w*.25,y+j*1.83,h-.25,2.8,.11,.06,'fff1cd')
            part(s*(w*.5-.45),0,h-.53,.25,d-.54,.23,'ad5e33' if store else 'afacac')
        return
    villa=kind=='villa'
    oak=['624128','be8965','976635','7f5436'][seed%4]
    for s in [-1,1]:
        # Hallway perimeter trim, reveals, miniature wall sconces.
        part(s*1.57,0,h-.11,.23,d-.53,.11,'fff0cc')
        for t in [-1,1]:
            y=t*d*.27
            mode=(seed%2+(s>0))%2
            a=s*(w/2-.32)
            cx=s*(w*.23+.89)
            for side in (-1,1):
                from properties import opening
                offset=side*opening(kind,seed,s,t,d)+t*d*.26
                part(s*1.64,offset,.1,.26,.11,2.76,oak)
                part(s*1.53,offset,.1,.04,.038,2.73,'d3b482')
            part(s*1.64,t*d*.26,2.82,.26,2*opening(kind,seed,s,t,d),.13,oak)
            # Deep window, glazing bars and a shaded treeline behind the glass.
            part(a,y,1.15,.026,2.24,1.46,'bcdbed')
            part(a-s*.025,y,1.15,.02,2.23,1.37,'b9dbdf')
            for k in [-1,0,1]:
                part(a-s*.057,y+k*1.11,1.12,.1,.058,1.55,'eee7d8')
            for z in [1.13,2.16,2.61]:
                part(a-s*.057,y,z,.093,2.28,.056,'eee7d8')
            # Wood surround and radiator beneath the sill.
            part(a-s*.117,y,1.05,.24,2.55,.079,oak)
            part(a-s*.09,y,.32,.12,1.49,.54,'e5e4db')
            for k in range(-7,8):
                part(a-s*.166,y+k*.095,.33,.049,.046,.52,'c7c6be')
            if t>0 and mode==1:
                px=s*(w/2-1.3)
                part(px+s*.33,y,1.05,.055,3.26,.92,'62829b')
                part(px-s*.52,y,.19,.045,3.11,.75,'e9e2d7')
                part(px-s*.33,y,1.925,.06,3.19,.042,'ffdf99')
                for k in [-1,0,1]:
                    part(px-s*.35,y+k*1.05,2,.068,1.016,.68,oak)
                    part(px-s*.41,y+k*1.05,2.11,.055,.44,.043,'d6c298')
                part(px,y-.88,1.095,.49,.49,.04,'97a7aa')
                for k in [-1,1]:
                    for j in [-1,1]:
                        lathe(m,px+k*.14,y+.85+j*.17,4.1,[(.114,0),(.109,.019),(0,.019)],'555965',8)
            if t>0 and mode==0:
                px=s*(w/2-1.3)
                for i in range(7):
                    part(px+(i-3)*.252,y+.903,.76,.239,.053,.65,'c5ac92')
                for i in [-1,1]:
                    pad(px+i*.46,y+.65,.65,.8,.46,.14,'fcfaf2')
                part(px,y-.75,.684,1.88,.48,.055,'d5bb92')
                part(px,y-1.65,.61,.32,.36,.05,oak)
                lathe(m,px,y-1.65,3.66,[(.13,0),(.07,.14),(.04,.22),(.17,.23),(.13,.46),(0,.46)],'efd19e')
            if t<0 and mode==0:
                px=s*(w/2-1.3)
                for k in range(-1,2):
                    pad(px,y+k*.8,.525,.79,.77,.145,'c5ac92')
                    part(px+s*.29,y+k*.8,.63,.17,.71,.46,'989274')
                pot(px-s*1.58,y,.56,.4)
            # Wood-framed panoramic print on the partition. Separate layers avoid coplanar art.
            art=s*w*.265
            part(art,t*.195,1.316,1.74,.028,1.047,'b9dbdf')
            part(art,t*.22,1.286,1.835,.065,.039,'c2a475')
            if not villa:
                pendant(cx,y,2.44,.26)
                continue
            # Loft detail at the seating group, limestone trim, and kitchen plinth.
            if t<0:
                for i in range(2):
                    part(cx,y,h-.22-i*.023,5.95-i*.34,4.53-i*.34,.08,'a8967a' if not i else 'fff1ce')
                part(cx,y,h-.277,5.48,4.09,.08,'f5f2e7')
                if mode==0:
                    for k in [-1,1]:
                        for j in [-1,1]:
                            pad(cx+2*k,y+j*.87,.7,.44,.48,.37,'c5ac92' if k==j else '6a887d')
                        for j in [-1,0,1]:
                            pad(cx+k*1.88,y+j,.608,.79,.922,.105,'95827a')
                    for i in range(4):
                        pendant(cx+cos(i*pi/2)*.73,y+sin(i*pi/2)*.85,2.37+.13*i,.235)
                    pot(cx+3.23,y-1.85,.08,1.36)
                else:
                    for i in [-1,1]:
                        pendant(cx,y+i*.74,2.27,.31)
                        for j in [-1,1]:
                            lathe(m,cx+i*.41,y+j*.76,3.89,[(.16,0),(.19,.029),(0,.032)],'eeede7',10)
            elif mode==1:
                part(cx,y,1.024,1.79,3.9,.091,'353b40')
                for k in [-1,0,1]:
                    part(cx-s*.785,y+k*1.18,.22,.056,1.13,.705,oak)
                    part(cx-s*.824,y+k*1.18,.84,.065,.56,.039,'d1b784')
                    lathe(m,cx-s*1.44,y+k,3.7,[(.34,0),(.34,.105),(.27,.14),(0,.14)],'989274',10)
                for k in (-1,1):
                    for j in (-1,1):
                        lathe(m,cx+k*.26,y+j*.33,4.152,[(.213,0),(.198,.012)],'b4b4ab',14)
                pot(cx,y-1.4,1.12,.48)
            else:
                pot(cx,y+1,.84,.38)
                part(cx-s*.35,y+.48,.865,.41,.23,.02,'d5cfb9')
                for j in range(3):part(cx,y-1.05,.84+.064*j,.45,.66,.063,oak)
            # Feature panelling under the library and beside the media console.
            if t<0:
                fy=-d/2+.27
                for j in [-1,1]:
                    part(cx+j*2.45,fy,.11,.97,.093,3.23,oak)
                    part(cx+j*2.91,fy+.069,.18,.039,.053,3.12,'f6db9e')
                    for i in range(4):
                        part(cx+j*2.49,fy+.168,.89+i*.59,.79,.29,.059,oak)
                        lathe(m,cx+j*2.51,fy+.18,3.95+i*.59,
                              [(.075,0),(.11,.085),(.087,.18),(.045,.236),(.05,.287),(0,.287)],
                              ['b09776','67887d','e7d5be','965746'][(i+j)%4],7)
            # Window-side reading lamps.
            lathe(m,s*(w/2-.95),t*(d/2-2.19),3.08,
                  [(.26,0),(.26,.04),(.036,.07),(.036,1.38),(.31,1.39),(.2,1.81),(0,1.81)],'d6b07b')
    for j in [-1,1]:
        pot(j*1.06,d/2-1.19,.08,1.07)
        for k in range(7):
            part(j*1.644,(k-3)*.087,.17,.054,.055,.81,oak)
    for k in range(-2,3):
        lathe(m,0,k*d*.181,3+h-.135,[(0,0),(.149,0),(.15,.036),(.13,.048)],'fff5d9')


def bake(m,w,d,h,kind,seed):
    """Subdivide large finishes for vertex lighting, leaving the collision mesh unchanged."""
    public=kind in ('warehouse','showroom','civic')
    step=1.54 if kind=='civic' else 1.95 if public else (1.07 if kind=='villa' else .79)
    output=[]
    bounds=set()
    i=0
    while i<len(m):
        tri,c,col=m[i]
        i+=1
        if not c or i==len(m) or tri[0]!=m[i][0][0] or tri[2]!=m[i][0][1] or c!=m[i][1]:
            output.append((tri,c,col))
            continue
        a,b,q=tri
        v=m[i][0][2]
        if col is not None and 3.11<q[2]<4.84 and q[2]==a[2]==b[2]==v[2]:
            bounds.add((min(a[0],q[0]),min(a[1],q[1]),max(a[0],q[0]),max(a[1],q[1])))
        # Hidden sides of the sealed envelope keep their original collision only.
        if (a[2]==q[2] and (a[2]<3.04 or a[2]>3+h+.1 and getattr(c,'key','')=='f5f2e7') or
            a[0]==q[0] and abs(a[0])>=w*.5-.01 or
            a[1]==q[1] and abs(a[1])>=d*.5-.01):
            if col is not None:output.extend([(tri,None,col),(m[i][0],None,col)])
            i+=1
            continue
        def span(p):return max(abs(x-y) for x,y in zip(a,p))
        u,t=span(b),span(v)
        if max(u,t)<2.8 or min(u,t)<.29 or not all(abs(a[j]+q[j]-b[j]-v[j])<.001 for j in range(3)):
            output.append((tri,c,col))
            continue
        if not (getattr(c,'key','') in ('e0dbcc','ece2d1','decfbe','f5f2e7','d6ddd8','7f5436','deb98c','624128',
                                       'be8965','e3b389','b5a488','b79070','7a7e76','577179','c4bca1','e0e0db','34353a')):
            output.append((tri,c,col))
            continue
        if col is not None:
            output.extend([(tri,None,col),(m[i][0],None,col)])
        i+=1
        # A ceiling tile has no furniture contacts, so it needs fewer light samples.
        spacing=2.31 if kind=='civic' and c.key=='f5f2e7' else step
        nu,nt=ceil(u/spacing),ceil(t/spacing)
        def point(x,y):
            return tuple(a[k]+(b[k]-a[k])*x/nu+(v[k]-a[k])*y/nt for k in range(3))
        for x in range(nu):
            for y in range(nt):
                p,r,s,l=point(x,y),point(x+1,y),point(x+1,y+1),point(x,y+1)
                output.extend([((p,r,s),c,None),((p,s,l),c,None)])
    m[:]=output
    from collections import defaultdict
    local=defaultdict(list)
    for a,b,u,v in bounds:
        for i in range(int((a-1)//2),int((u+1)//2)+1):
            for j in range(int((b-1)//2),int((v+1)//2)+1):
                local[i,j].append((a,b,u,v))
    @lru_cache(None)
    def factors(x,y,z):
        dx=w*.5-abs(x)
        dy=d*.5-abs(y)
        side=abs(abs(y)-d*.27)
        wall=min(dx,dy)
        if not public:
            if abs(x)>1.72:wall=min(wall,abs(y))
            if side>1.05:wall=min(wall,abs(abs(x)-1.75))
        corner=max(0,1-wall/.99)
        contact=0
        if z<.44:
            for a,b,u,v in local[int(x//2),int(y//2)]:
                r=max(a-x,x-u,0)**2+max(b-y,y-v,0)**2
                contact=max(contact,.52*exp(-r*5.6))
        near=max(0,min(1,(z-.03)/.88))
        shade=(1-contact)*(1-.32*corner)*(.63+.37*near)
        ceiling=max(0,(z-h+.68)/.68)
        shade*=1-.12*ceiling
        # Ambient daylight through side glazing, warm direct and bounced light under fixtures.
        sky=exp(-.085*(dx-.53)**2-.21*side**2-.26*(z-1.47)**2)
        lamp=exp(-.24*((abs(x)-w*.23-.89)**2+side*side))
        if abs(x)<1.84:
            ry=y-round(y/(d*.181))*(d*.181)
            lamp=.94*exp(-.45*(x*x+ry*ry))
        if public:
            lamp=.8*exp(-.055*(abs(x)-w*.24)**2)
            sky=.34
        fill=.88 if public else .82
        if kind=='civic':
            # Falloff from the facade glazing, counter spotlights and waiting rows.
            sky=.13+.69*exp(-.18*(dx-.89)**2-.19*(z-1.57)**2)
            strip=abs(x)-1.74-2.96*round((abs(x)-1.74)/2.96)
            lamp=.58*exp(-(.19+.61*ceiling)*strip**2)
            lamp+=.44*exp(-.19*(y-3.11)**2-.004*x*x)
            if y>7 and abs(x)<6:lamp+=.85*exp(-.33*(z-2.84)**2)
            fill=.76
        warmth=(.44+.21*ceiling)*lamp
        return tuple(shade*(fill+sky*cool+warmth*hot) for cool,hot in [(.41,1),(.50,.76),(.61,.46)])
    def sample(p,base,key):
        if key in ('fff1ce','fff5d9','fff2c6','fff0b4','bcdbed','fff1cd','b9dbdf','ffdf99'):return base
        coeff=factors(*(i/128 for i in p))
        return tuple(min(255,round(ch*f)) for ch,f in zip(base,coeff))
    return sample

def frontage(m,w,d,H,kind,seed,cube,quad):
    """Street-facing decoration, staying inside existing approach and balcony envelopes."""
    def p(x,y,z,b,t,k,c):
        cube(m,x,y,3+z,b,t,k,c,False)
    f=-d/2
    if kind=='shed':return
    if kind in ('warehouse','showroom'):
        for s in [-1,1]:
            x=s*w*.235
            if kind=='warehouse':
                p(x,f-.254,.06,4.54,.056,3.62,'bfc2c3')
                for j in range(3):p(x+(j-1)*1.32,f-.294,2.36,1.18,.05,.56,'405467')
                for side in (-1,1):p(x+side*2.32,f-.23,.02,.21,.37,3.89,'404a50')
            else:
                p(s*w*.27,f-.16,.31,w*.425,.23,3.74,'28333e')
                for k in range(4):
                    p(s*(w*.27+(k-1.5)*w*.102),f-.31,.44,w*.099,.08,3.45,'677f8b')
                p(s*w*.27,f-.38,3.25,w*.42,.11,.076,'c6cbd1')
    elif kind in ('cottage','villa','club'):
        for s in [-1,1]:
            # Metal downpipes, cuffs, contrasting corner boards and canopy brackets.
            x=s*(w*.5-.17)
            p(x,f-.28,.18,.126,.14,H-.12,'3f4240')
            for z in [.28,1.67,3.18]:p(x,f-.28,z,.17,.175,.08,'838580')
            p(s*1.16,f-.2,.07,.135,.19,2.71,'704d36')
            p(s*1.81,f-.28,1.63,.22,.17,.51,'292b29')
            p(s*1.81,f-.39,1.72,.16,.11,.31,'ffe5aa')
            p(s*2.25,f-1.77,2.65,.49,.54,.18,'e0d8c4')
            if kind!='villa' and seed%3!=1:
                for j in range(4):p(s*(w/2+.07),f+(.6+j*.29),H+.35+j*.128,.13,.24,.058,'3d4342')
        p(0,f-.24,2.77,2.61,.41,.115,'342b26')
        p(0,f-.27,.034,2.18,.51,.05,'8e8073')
    else:
        commercial=w>=14 and seed%3!=1
        if commercial:
            p(0,f-.275,.026,2.44,.095,2.67,'7695ab')
            p(0,f-.86,2.87,2.9,1.24,.084,'373f46')
        else:
            p(0,f-.25,.025,2.38,.09,2.59,'724439')
        for side in [-1,1]:
            p(side*(w/2-.18),f-.185,.06,.29,.33,H-.08,'747977' if seed%2 else 'd1c6b3')
            p(side*1.29,f-.23,0,.21,.42,2.82,'353b40')
            p(side*1.22,f-.455,1.88,.119,.027,.64,'ffe8bc')
        if commercial:
            # A narrow brushed fascia and a backlit shop sign above the front entrance.
            p(0,f-1.64,2.77,3.66,.11,.49,'213d42')

        if H>10:
            # Glazed stairwells on selected blocks, articulated roof lines on the others.
            if seed%4 in (0,2):
                x=(w*.5-2.35)*(-1 if seed%4==0 else 1)
                p(x,f-.64,3.41,3.41,1.29,H-2.54,'353b40')
                for j in range(1,round(H/3.55)):
                    y=f-1.31
                    a=3.55*j+.25
                    quad(m,(x-1.4,y,a+3),(x+1.4,y,a+3),(x+1.4,y,a+5.88),(x-1.4,y,a+5.88),'97b2ba')
                    if j%2==0:
                        p(x,f-1.34,a-.153,3.59,.27,.135,'d1c9bc')
                for du in [-1,1]:
                    p(x+du*1.56,f-1.296,3.53,.178,.21,H-2.96,'d5cfc6')
            if seed%4==3:
                for j in [-1,1]:
                    p(j*w*.24,.725,H+.19,1.19,1.46,1.69,'bfc2c3')
                    p(j*w*.24,.725,H+1.88,1.41,1.72,.16,'414649')
            # Different profiles for post-war flats, contemporary offices and brick blocks.
            if seed%3==1:
                x=w*.5-1.53
                p(x,f-.19,3.56,2.31,.37,H-3.56,'849591')
                for k in [-1,0,1]:p(x+k*.62,f-.44,3.59,.093,.24,H-3.64,'dbdace')
            elif seed%3==0:
                p(0,f-.24,H-.45,w+.57,.61,.29,'d7d0bf')
                p(0,f-.24,H-.16,w+.78,.73,.12,'343e49')
            else:
                for s in (-1,1):
                    p(s*(w*.5-.63),f-.3,3.54,.27,.52,H-3.55,'683f32')
