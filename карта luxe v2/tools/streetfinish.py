"""Street-scale details. The collidable envelope belongs to the base mesh."""
from math import sin,cos,pi
from functools import lru_cache
from materials import rgb
from frontage import sign

@lru_cache(None)
def fascia(label):
    m=[]
    def quad(mesh,a,b,c,d,tone):
        mesh.extend([((a,b,c),rgb(tone),None),((a,c,d),rgb(tone),None)])
    sign(m,quad,label,0,-.07,.11,.042,'fff2d2')
    # Flat cutout at shop scale, no hidden back or edge geometry.
    return [tri for tri,tint,col in m if tint.key=='fff2d2']

def business(m,f,seed):
    label=['КАФЕ','ХЛЕБ','АПТЕКА','КНИГИ','СПОРТ','ЦВЕТЫ','ОПТИКА','ПИЦЦА'][seed%8]
    for tri in fascia(label):
        m.append((tuple((x,f-1.65+y,z+5.77) for x,y,z in tri),rgb('fff2d2'),None))

def enrich(m,cube,quad,w,d,H,kind,index,number):
    f=-d/2
    def part(x,y,z,a,b,h,c):cube(m,x,y,z+3,a,b,h,c,False)
    def strip(a,b,z,h,y,c):
        quad(m,(a,y,z+3),(b,y,z+3),(b,y,z+h+3),(a,y,z+h+3),c)
    # Every street address has a unique enamel number plate and fixings.
    x=-1.83 if kind in ('urban','office','showroom') else -1.42
    y=f-(.565 if kind in ('urban','office','showroom') else .36)
    z=2.17
    strip(x-.36,x+.36,z-.05,.41,y,'e0e2d9')
    strip(x-.338,x+.338,z-.03,.37,y-.014,'203956')
    digits(str(number),x,y-.034,z,.285,strip)
    for side in (-1,1):
        a=x+side*.302
        strip(a-.014,a+.014,z+.13,.035,y-.03,'b6c1c5')
    if kind in ('villa','cottage','club'):
        for side in (-1,1):
            u=side*(w/2-.73)
            strip(u-.17,u+.17,.28,.63,f-.09,'4e504b')
            for j in range(5):
                strip(u-.14,u+.14,.35+j*.11,.037,f-.11,'9b9c90')
        # Wooden joinery at the porch and a brass door pull.
        for k in (-1,1):
            strip(k*.9-.063,k*.9+.063,.09,2.54,f-.306,'724d3a')
        strip(.53,.605,.96,.35,f-.364,'ccaa70')
        for j in range(3):
            strip(-.73,.73,2.18+.12*j,.05,f-.31,'8b684c')
    if kind in ('warehouse','showroom'):
        for side in (-1,1):
            u=side*w*.235
            strip(u-.48,u+.48,3.98,.54,f-.64,'24313b')
            digits('01' if side<0 else '02',u,f-.675,4.04,.42,strip)
    if kind in ('office','urban'):
        # Brass call buttons and intercom slit on the street side.
        strip(1,1.21,1.18,.45,f-.56,'30383d')
        strip(1.04,1.17,1.48,.098,f-.58,'8fb3a0')
        for j in range(3):
            strip(1.05,1.16,1.23+j*.069,.023,f-.58,'c0bbae')
        for k in (-1,1):
            u=k*(w/2-.72)
            strip(u-.25,u+.25,.15,.31,f-.13,'333b40')
            for j in range(3):strip(u-.235,u+.235,.19+.083*j,.032,f-.159,'8b9296')
    if kind in ('cottage','club','villa','shed'):
        # Roof flashing, eaves, porch joinery, chimney courses and threshold.
        for s in [-1,1]:
            part(0,s*(d/2+.39),H+.085,w+.99,.14,.13,'343c42')
            part(s*(w/2-.87),f-.21,.16,.105,.11,H-.18,'676e70')
            if kind=='shed':continue
            part(s*2.24,f-1.8,2.38,.46,.47,.18,'b9b7aa')
            for j in range(4):part(s*2.24,f-1.8,.18+j*.106,.47,.49,.039,'b7b8ad')
            if kind!='villa' and s==1:
                for j in range(4):part(w*.29,d*.14,H+min(d*.23,4)+.33+j*.13,.92,.93,.045,'7b5445')
        if kind!='shed':
            part(0,f-1.21,2.89,5.26,2.46,.086,'624128')
            part(0,f-1.28,.027,4.81,2.29,.047,'ada696')
            for i in range(6):part(0,f-.37-.36*i,.057,4.63,.036,.023,'a29d94')
            part(0,f-.66,.079,1.84,.76,.022,'34353a')
            for j in range(3):
                part(0,f-2.37,2.67+j*.114,5.18,.085,.062,'85583a')
    elif kind=='warehouse':
        # Loading numbers, dock seals, door tracks and caution markings.
        for side in (-1,1):
            x=w*.235*side
            for j in (-1,1):
                for k in range(3):strip(x+j*2.52-.106,x+j*2.52+.106,.18+k*.29,.139,f-.565,'33383f')
            for k in range(5):strip(x-2.17,x+2.17,.32+k*.38,.043,f-.31,'686c70')
            part(x,f-.48,3.81,1.68,.37,.09,'3a4041')
            part(x,f-.48,3.75,1.47,.26,.06,'ffe7b5')
            for j in range(4):part(side*(w/2+.08),d*(j/4-.375),.2,.18,.21,H-.17,'414850')
    else:
        for s in [-1,1]:
            # Narrow pipe runs, a drip edge and an entrance intercom.
            part(s*(w/2+.12),d*.32,.14,.17,.17,H+.22,'747b7d')
            part(s*(w/2+.14),0,H+.62,.22,d+.35,.087,'43494e')
            part(s*1.06,f-.48,1.25,.161,.12,.32,'424746')
            if H>9:
                for i in range(1,int(H/3.55),2):
                    x=s*(w/2-1.28)
                    strip(x-.46,x+.46,i*3.55+.14,.49,f-.33,'bfbbb0')
                    for j in range(3):strip(x-.37,x+.34,i*3.55+.19+j*.119,.049,f-.38,'4e5352')
        if kind=='showroom':
            for i in range(-3,4):
                if i:part(i*w*.12,f-.53,.18,.088,.13,3.88,'a4adb0')
            part(0,f-1.54,2.95,5.56,2.39,.11,'3b4855')
        elif w>=14 and index%3!=1:
            business(m,f,index)
            for side in (-1,1):
                mid=side*(w*.25+.65)
                span=w*.5-2.35
                for j in (-1,0,1):
                    x=mid+j*span*.25
                    strip(x-.038,x+.038,.4,1.92,f-.42,'bbc0bb')
                strip(mid-span*.48,mid+span*.48,1.96,.072,f-.433,'d0cec6')
                for j in range(6):
                    x=mid+span*.108*(j-2.5)
                    b=span*.109
                    h=.7+.2*sin(j+index)
                    strip(x-b*.55,x+b*.55,.58,h,f-2.09,'9bc384')
        else:
            part(0,f-.88,2.73,2.96,1.24,.094,'51565b')
            part(0,f-1.52,2.72,2.98,.11,.13,'b1aba0')

def container(m,quad,x,y,z):
    # Ribbed sides and door locking bars. Merely painted detail at a distance.
    for s in (-1,1):
        u=x+s*1.268
        for j in range(17):
            v=y-5.68+.695*j
            p=[(u,v,z+.13),(u,v+.082,z+.13),(u,v+.082,z+2.47),(u,v,z+2.47)]
            quad(m,*(p if s==1 else p[::-1]),'434942')
        v=y+s*6.021
        for j in [-1,0,1]:
            t=x+j*.79
            p=[(t,v,z+.085),(t+.069,v,z+.085),(t+.069,v,z+2.48),(t,v,z+2.48)]
            quad(m,*(p[::-1] if s==1 else p),'b0ad9e')


def digits(value,x,y,z,h,strip):
    # Seven-segment strokes on a local facade, no additional texture dictionary.
    for i,c in enumerate(value):
        left=x+(i-(len(value)-1)*.5)*.67*h-.25*h
        for j in ('012345','12','01643','01623','5612','05623','056432','012','0123456','015623')[int(c)]:
            if j in '036':
                low=z+{'0':.89,'3':0,'6':.445}[j]*h
                strip(left,left+.5*h,low,.105*h,y,'fff7dc')
            else:
                a=left+(.395*h if j in '12' else 0)
                strip(a,a+.105*h,z+(.5*h if j in '15' else 0),.49*h,y,'fff7dc')
