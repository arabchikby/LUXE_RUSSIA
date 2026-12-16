"""Single-storey playable office suites. One IPL origin per address.
Local axes in a room: X along the partition, +Y from door towards windows.
"""
from math import sin,cos,pi,exp
from functools import lru_cache
from architecture import lathe,bake
from frontage import sign
from materials import rgb
from streetfinish import digits

# Two street-side rooms, two far-side rooms, and the room behind reception.
PROGRAM={
 'city':'registry archive mayor council lounge',
 'police':'intake briefing dispatch archive chief',
 'traffic':'registry theory dispatch intake lounge',
 'rescue':'lockers dispatch briefing equipment chief',
 'hospital':'exam lab ward consult staff',
 'press':'editing studio newsroom meeting staff',
 'bank':'cash consult meeting director archive',
 'alfa':'consult private cash meeting staff',
 'vtb':'cash business director training archive',
 'tbank':'support meeting private consult lounge',
 'ozon':'consult support training business staff',
 'psb':'business cash briefing director archive',
 'mts':'support consult cash private lounge',
 'taxi':'dispatch training lockers director staff',
 'taxiriver':'staff dispatch consult lockers archive',
 'taxidock':'equipment lockers dispatch briefing chief',
 'garage':'workshop lockers lounge stores meeting',
 'pier':'stores meeting dispatch archive lounge',
 'clubhouse':'lounge billiards meeting private staff'
}
NAMES={
 'registry':'Окна приёма','archive':'Архив','mayor':'Кабинет мэра','council':'Зал совета',
 'lounge':'Гостиная','intake':'Приём заявлений','briefing':'Зал совещаний','dispatch':'Диспетчерская',
 'chief':'Кабинет начальника','theory':'Класс теории','lockers':'Раздевалка','equipment':'Инвентарная',
 'exam':'Смотровая','lab':'Лаборатория','ward':'Палата','consult':'Кабинет консультаций',
 'staff':'Комната персонала','editing':'Монтажная','studio':'Телестудия','newsroom':'Редакция',
 'meeting':'Переговорная','cash':'Кассовый зал','director':'Кабинет директора',
 'private':'Индивидуальное обслуживание','business':'Корпоративный отдел','training':'Учебный класс',
 'support':'Служба поддержки','workshop':'Мастерская','stores':'Склад','billiards':'Бильярдная'
}
# Short door legends are triangulated into the mesh just like the exterior letters.
LEGEND=dict(registry='ПРИЕМ',archive='АРХИВ',mayor='МЭР',council='СОВЕТ',
    lounge='ОТДЫХ',intake='ПРИЕМ',briefing='ЗАЛ',dispatch='СВЯЗЬ',
    chief='КАБИНЕТ',theory='ТЕОРИЯ',lockers='ФОРМА',equipment='ИНВЕНТАРЬ',
    exam='ОСМОТР',lab='АНАЛИЗЫ',ward='ПАЛАТА',consult='ПРИЕМ',staff='ПЕРСОНАЛ',
    editing='ВИДЕО',studio='СТУДИЯ',newsroom='РЕДАКЦИЯ',meeting='ВСТРЕЧИ',
    cash='КАССЫ',director='ДИРЕКТОР',private='ПРЕМИУМ',business='БИЗНЕС',
    training='КЛАСС',support='СЕРВИС',workshop='РЕМОНТ',stores='СКЛАД',billiards='БИЛЬЯРД')
H=3.52
INK='2a343e'
MILK='edece6'
LIGHT='fff1cd'
WOOD='976635'
METAL='707b83'
GLASS='324957'

def suite(env,role,title,accent):
    m=[]
    seed=list(PROGRAM).index(role)
    industrial=role in ('garage','pier','taxidock','rescue')
    warm=role in ('city','clubhouse','taxiriver','psb','ozon','press')
    clinic=role=='hospital'
    dark=role in ('tbank','clubhouse','press','garage','pier')
    wood='624128' if warm or dark else 'a97c52'
    wall='bb5b39' if industrial else 'd6ddd8' if clinic else 'ece2d1'
    fascia='284039' if role=='bank' else INK if role in ('tbank','taxi','city','clubhouse') else accent
    hall=4.74+seed%3*.21
    depth=8.48
    half=hall+depth
    programs=PROGRAM[role].split()
    layout=[]
    lamps=[]
    # Local orthonormal frames keep triangle winding identical on both sides.
    def frame(cx,cy,s):
        def pt(x,y,z):
            return (cx+s*y,cy-s*x,3+z) if s else (cx+x,cy+y,3+z)
        def box(x,y,z,w,d,h,c,solid=False):
            u,v,t=pt(x,y,z)
            env['cube'](m,u,v,t,d if s else w,w if s else d,h,c,solid)
        def panel(x,y,z,w,h,c):
            env['quad'](m,pt(x-w/2,y,z),pt(x+w/2,y,z),pt(x+w/2,y,z+h),pt(x-w/2,y,z+h),c)
        def spin(x,y,z,profile,c,n=10):
            lathe(m,*pt(x,y,z),profile,c,n)
        def label(text,x,y,z,size,c):
            cut=[]
            sign(cut,env['quad'],text,x,y,z,size,c)
            for tri,col,_ in cut:
                if col.key==c:m.append((tuple(pt(*a) for a in tri),col,None))
        def num(value,x,y,z,h):
            digits(str(value),x,y,z,h,lambda a,b,l,t,v,c:panel((a+b)/2,v,l,b-a,t,c))
        def plant(x,y,scale=1):
            spin(x,y,.075,[(.2*scale,0),(.285*scale,.52*scale),(.3*scale,.56*scale),(0,.56*scale)],'b6b3a7')
            box(x,y,.08,.42*scale,.42*scale,.55*scale,None,True)
            for j in range(14):
                a=j*2.4
                dx,dy=cos(a)*scale,sin(a)*scale
                z=.08+scale*.54
                h=scale*(.44+.083*(j%8))
                r=.34+.042*(j%5)
                points=[pt(x,y,z),pt(x+dx*.23+dy*.095,y+dy*.23-dx*.095,z+h*.67),
                        pt(x+dx*r,y+dy*r,z+h),pt(x+dx*.19-dy*.092,y+dy*.19+dx*.092,z+h*.73)]
                for ring in (points,points[::-1]):env['quad'](m,*ring,('355f42','738d56','4a7947')[j%3])
        def pad(x,y,z,w,d,h,c):
            # Narrow chamfer around the seams, crowned upper face.
            a,t=w/2,d/2
            k=min(.088,.37*h,.35*min(w,d))
            def ring(r,dz):
                return [pt(x+u,y+v,z+dz) for u,v in
                        [(-a+k,-t+r),(a-k,-t+r),(a-r,-t+k),(a-r,t-k),
                         (a-k,t-r),(-a+k,t-r),(-a+r,t-k),(-a+r,-t+k)]]
            low,mid,top=ring(0,0),ring(0,h-k),ring(k*.8,h)
            for j in range(8):
                env['quad'](m,low[j-1],low[j],mid[j],mid[j-1],rgb(c,.7+.1*cos(j)))
                env['quad'](m,mid[j-1],mid[j],top[j],top[j-1],rgb(c,.91))
                m.append(((top[j-1],top[j],pt(x,y,z+h+.017)),rgb(c),None))
        def seat(x,y,back=1,c='577179',width=.62):
            # Steel underframe, upholstered back and separate seat.
            box(x,y,.08,width*.82,.48,.46,None,True)
            for t in (-1,1):box(x+t*width*.38,y,.075,.049,.47,.39,INK)
            pad(x,y,.44,width,.57,.14,c)
            box(x,y+.26*back,.56,width,.124,.54,c,True)
            box(x,y+.328*back,.58,width*.89,.03,.47,INK)
        def table(x,y,w,d,z=.87,c=WOOD):
            box(x,y,z-.09,w,d,.09,c,True)
            box(x,y,z-.15,w-.12,d-.12,.06,INK)
            for i in (-1,1):
                box(x+i*(w*.5-.14),y,.079,.106,d-.18,z-.205,INK,True)
        def screen(x,y,z,w=1,c='42788d'):
            box(x,y,z,w*.45,.26,.04,INK)
            box(x,y,z+.036,.09,.09,.25,METAL)
            box(x,y,z+.22,w,.086,w*.57,INK)
            panel(x,y-.06,z+.26,w-.08,w*.57-.08,c)
            panel(x-w*.24,y-.074,z+.31,w*.27,w*.57-.19,'263d50')
            for j in range(3):
                panel(x+w*.13,y-.08,z+.33+j*w*.091,w*(.31+.056*(j%2)),.024,'bbd8db')
            box(x,y-.29,z,.53,.175,.03,'393d43')
        def lamp(x,y,wide=1.6):
            lamps.append(pt(x,y,H-.13))
            box(x,y,H-.105,wide+.13,.42,.1,'4c555c')
            box(x,y,H-.122,wide,.327,.03,LIGHT)
        def pendant(x,y,z,color):
            lamps.append(pt(x,y,z))
            box(x,y,z+.31,.035,.035,H-z-.31,INK)
            spin(x,y,z,[(.365,0),(.34,.09),(.13,.28),(.064,.34),(0,.34)],color,12)
            spin(x,y,z,[(0,-.045),(.34,0)],'fff2c6',12)
        return pt,box,panel,spin,label,num,plant,seat,table,screen,lamp,pendant,pad

    pt,b,panel,spin,label,num,plant,seat,table,screen,lamp,pendant,pad=frame(0,0,0)
    b(0,0,-.27,half*2+.48,20.48,.27,'b7b8ad',True)
    b(0,0,H,half*2+.48,20.48,.23,'f5f2e7',True)
    for s in (-1,1):
        b(s*(half+.106),0,0,.212,20.4,H,'ece2d1',True)
        b(0,s*10.1,0,2*half,.2,H,'e0dbcc',True)
    b(0,0,0,2*hall,20,.069,'7f5436' if warm else 'c4bca1' if industrial else 'e0e0db')
    b(0,-8.56,.073,3.53,2.44,.019,'34353a')
    b(0,-9.91,.08,3,.13,2.61,'7695ab')
    for s in (-1,1):
        b(1.52*s,-9.86,.06,.1,.16,2.71,INK)
        b(s*.17,-9.79,.89,.047,.09,.59,'cca567')
    b(0,-9.86,2.69,3.13,.19,.14,INK)
    # Continuous side partitions with real portal openings, 1.92 m between jambs.
    split=-.42+(.35 if seed%2 else -.35)
    rear=5.22
    for side in (-1,1):
        x=side*hall
        b(side*(hall+depth*.5),split,0,depth,.18,H,'d6ddd8',True)
        for row,(lo,hi) in enumerate([(-10,split),(split,10)]):
            cy=(lo+hi)*.5
            door=(-4.8 if not row else 3.22)+.21*side*(seed%3-1)
            for a,d in [(lo,door-1.04),(door+1.04,hi)]:
                b(x,(a+d)*.5,0,.2,d-a,H,wall,True)
                b(x,(a+d)*.5,.068,.26,d-a,.146,INK)
                b(x,(a+d)*.5,H-.27,.29,d-a,.26,'d1cdc1')
            b(x,door,2.68,.2,2.08,H-2.68,wall,True)
            b(x,door,2.58,.28,2.21,.125,wood,True)
            for k in (-1,1):
                b(x,door+k,.072,.28,.106,2.53,wood,True)
            b(x,door,.072,.29,1.91,.023,'b8a78d')
            index=2*row+(side>0)
            axis=frame(0,door,side)
            axis[1](0,hall-.135,2.82,2.07,.082,.42,fascia)
            axis[5](101+index,-.72,hall-.195,2.92,.211)
            txt=LEGEND[programs[index]]
            axis[4](txt,.26,hall-.195,2.945,min(.028,1.37/(6.6*len(txt))),LIGHT)
            # Open leaf parked against the partition on the office side.
            b(x+side*.207,door-1.58,.09,.074,1.01,2.46,wood)
            b(x+side*.278,door-1.95,1.12,.084,.19,.05,'b8985b')
            layout.append(dict(no=101+int(index),use=programs[index],name=NAMES[programs[index]],
                               side=side,door=round(door,3),cy=round(cy,3),span=round(hi-lo,3)))
    passage=hall-1.38
    for a,d in [(-hall,passage-1.06),(passage+1.06,hall)]:
        b((a+d)*.5,rear,0,d-a,.22,H,'d6ddd8',True)
    b(passage,rear,2.65,2.12,.22,H-2.65,'d6ddd8',True)
    b(passage,rear,2.55,2.27,.31,.12,wood,True)
    for s in (-1,1):b(passage+s*1.015,rear,.07,.103,.31,2.51,wood,True)
    b(passage,rear-.14,2.79,2.08,.08,.44,fascia)
    num(105,passage-.72,rear-.199,2.91,.211)
    label(LEGEND[programs[4]],passage+.27,rear-.199,2.932,.026,LIGHT)
    layout.append(dict(no=105,use=programs[4],name=NAMES[programs[4]],side=0,door=round(passage,3),cy=7.61,span=4.78))
    # Lobby joinery, lit niche and small-scale directional lettering.
    b(-1.18,5.016,.08,6.29,.172,3.36,wood if warm else INK)
    for j in range(19):
        b(-4.22+.159*j,4.89,.09,.075,.114,3.32,WOOD if not industrial else METAL)
    b(-.21,4.835,.34,4.55,.22,2.71,fascia)
    b(-.21,4.692,2.995,4.59,.115,.052,LIGHT)
    label(title,-.21,4.674,2.094,min(.082,4.08/(6.46*len(title))),'fff1cd')
    b(-.21,4.68,1.91,1.32,.056,.031,'e7b873')
    plant(-2.86,4.36,1.02)
    counter=2.14 if role in ('bank','city','hospital','police') else 1.78
    shift=-.34 if seed%3 else -.12
    b(shift,1.49,.08,counter*2,1.08,.95,'353b40' if dark else wood,True)
    b(shift,1.49,1.03,counter*2+.18,1.19,.088,'ddd6cd',True)
    b(shift,.928,.19,counter*2-.082,.09,.71,'e0dbcc' if clinic else fascia)
    b(shift,.868,.89,counter*2,.052,.034,LIGHT)
    if warm or seed%3==1:
        for j in range(24):b(shift+counter*(j-11.5)/12,.85,.2,.052,.073,.66,WOOD)
    for s in (-1,1):
        screen(shift+s*counter*.56,1.63,1.118,.76)
        seat(shift+s*counter*.56,2.71)
        b(shift+s*(counter-.14),1.29,1.12,.245,.27,.048,'f4ebda')
        b(s*2.69,-2.39,.073,.059,14.63,.011,'b39763' if warm else accent)
        b(s*(hall-.29),-2.47,H-.29,.63,14.95,.27,'e1dfd4')
        b(s*(hall-.62),-2.47,H-.248,.08,14.94,.061,LIGHT)
        for j in range(3):
            xx=s*(hall-.57)
            b(xx,-2.28+j*.85,.11,.77,.82,.37,INK,True)
            b(xx,-2.28+j*.85,.48,.79,.816,.129,'657694' if not warm else 'b5a488')
            b(xx+s*.327,-2.28+j*.85,.61,.123,.819,.65,'577179',True)
        plant(s*(hall-.54),-7.28,1.12)
        for y in [-7.78,-4.41,-1.05,2.31]:
            lamp(s*2.23,y,1.43)
    for j in (-1,0,1):
        if warm or dark:pendant(j*1.35,1.27,2.52,'b78449' if warm else accent)
        else:lamp(0,3*j-2.09,1.56)
    if industrial or dark:
        for y in (-8.9,-6.1,-3.4,-.5,2.87):
            b(0,y,H-.166,2*hall-.14,.165,.156,INK)
    else:
        for x in (-1.36,1.36):b(x,-2.43,H-.11,.057,15.06,.105,'a49b81')
    # Floor directory next to the waiting seats.
    for s in (-1,1):
        wframe=frame(0,-1.4,s)
        wframe[1](0,hall-.143,1.62,2.31,.088,1.11,INK)
        for j in range(2):
            wframe[5](101+int(s>0)+2*j,-.674,hall-.212,2.244-.43*j,.206)
            txt=LEGEND[programs[int(s>0)+2*j]]
            wframe[4](txt,.294,hall-.218,2.265-.43*j,min(.026,1.45/(6.6*len(txt))),LIGHT)
    # Equipment at the front desk reflects what the visitor came to do.
    if clinic:
        panel(-.21,4.652,1.28,.44,.123,LIGHT)
        panel(-.21,4.641,1.12,.123,.44,LIGHT)
        for s in (-1,1):b(s*2.55,-3.39,.082,.099,12.9,.014,'397880')
    if role in ('bank','alfa','mts','vtb','ozon','tbank','psb'):
        for side in (-1,1):
            # Self service consoles stand outside the fan of paths to the service rooms.
            x=side*(hall-.72)
            b(x,-8.66,.08,1.06,.72,2.03,INK,True)
            b(x,-8.66,2.11,1.08,.73,.21,accent)
            b(x,-8.273,1.22,.84,.06,.64,'496575')
            b(x,-8.18,1.035,.86,.32,.11,'a3acb3')
            b(x,-8.263,.78,.47,.09,.1,'121d24')
        if role in ('vtb','psb','bank'):
            for j in range(3):
                b(shift+(j-1)*1.69,1.59,1.12,.061,.98,1.03,'b7a67d')
                b(shift+(j-1)*1.69,1.59,2.15,.094,.99,.075,LIGHT)
    if role in ('taxi','taxidock','taxiriver','traffic','rescue'):
        b(0,1.71,2.46,3.27,.164,.64,INK)
        for x in (-1.18,1.18):b(x,1.71,3.1,.058,.074,.42,METAL)
        for j in range(3):
            num(17+j*6,(j-1)*1.04,1.604,2.635,.29)
            panel((j-1)*1.04,1.609,2.53,.78,.044,accent)
    if role in ('garage','pier','clubhouse'):
        for s in (-1,1):
            for j in range(4):
                b(s*3.39,-6.69+1.38*j,H-.244,.132,.86,.067,'ae7648')
            b(s*3.39,-3.91,H-.18,.29,11.6,.11,'624128')
    layout.sort(key=lambda item:item['no'])

    for item in layout:
        side=item['side']
        use=item['use']
        if not side:continue
        cy=item['cy']
        pt,b,panel,spin,label,num,plant,seat,table,screen,lamp,pendant,pad=frame(side*hall,cy,side)
        a=item['span']*.5
        finish='34353a' if use in ('studio','editing','training','private','briefing') else (
                'e0e0db' if clinic else 'c4bca1' if use in ('stores','equipment','workshop','lockers') else
                '7f5436' if warm or use in ('meeting','director','mayor','billiards') else 'deb98c')
        b(0,4.24,0,a*2,8.48,.069,finish)
        # Window reveals, blinds, radiators and ceiling coves.
        b(0,8.34,.08,a*2,.104,.194,INK)
        for s in (-1,1):
            b(s*(a-.123),4.24,.072,.099,8.16,.143,wood)
            b(s*(a-.29),4.24,H-.214,.48,8.29,.203,'e5e0d4')
            b(s*(a-.57),4.24,H-.19,.067,8.19,.046,LIGHT)
            for y in (2.15,5.9):lamp(s*1.9,y,2.02)
        if use not in ('studio','archive','stores','equipment','editing'):
            b(0,8.344,.79,5.96,.18,2.26,'263a47')
            for j in range(-2,3):
                panel(j*1.149,8.23,.894,1.094,2.05,'b9dbdf')
                b(j*1.149,8.195,2.41,1.16,.066,.056,MILK)
            b(0,8.149,.788,6.27,.53,.095,'ddd6cd')
            for j in range(4+seed%4):b(0,8.11,2.936-j*.075,5.92,.103,.047,'c5c3b5')
            b(0,8.118,.21,3.37,.18,.45,'d2d1c8',True)
            for j in range(15):panel((j-7)*.219,8.006,.24,.048,.37,'838987')
            plant(-2.59,7.44,1.07)
        else:
            b(0,8.32,.08,a*2-.22,.18,H-.13,INK if use in ('studio','editing') else '849591')
            for j in range(-9,10):b(j*.421,8.18,.12,.13,.15,H-.26,'4b4643' if dark else METAL)
        # The approach from each doorway stays clear to a depth of 2.65 m.
        if use in ('director','consult','intake','business','mayor','private'):
            executive=use in ('director','mayor','private')
            b(0,4.97,.074,5.22,4.42,.022,'577179' if executive else 'b5a488')
            table(0,5.26,3.37 if executive else 2.61,1.21,.88,wood)
            b(0,4.82,.23,2.22,.118,.52,wood)
            screen(.63,5.39,.88,.91)
            b(-.56,5.16,.881,.54,.45,.032,MILK)
            b(-.6,5.16,.919,.36,.21,.021,accent)
            seat(0,6.51,1,'577179',.81)
            for s in (-1,1):
                seat(s*.73,3.79,-1,'b79070')
                b(s*3.42,5.9,.09,.57,2.51,.81,'80553f',True)
                b(s*3.42,5.9,.9,.64,2.63,.083,'ddd6cd')
                for j in range(5):
                    b(s*3.42,5.31+j*.165,.985,.34,.131,.48+j%3*.057,('4d7452','865353','657694')[j%3])
            if executive:pendant(0,5.18,2.58,'c89b60')
        elif use in ('meeting','council','briefing','training','theory'):
            # Two rows face the display in classrooms. The council table runs lengthwise.
            b(0,7.89,1.21,3.46,.16,1.79,INK,True)
            panel(0,7.791,1.32,3.23,1.57,'263c50')
            for j in range(7):
                panel(-1.23+j*.271,7.75,1.51,.163,.24+(.15*j)%1,'8fcec4')
                panel(1.02,7.75,1.49+j*.166,.71-j%3*.11,.056,'eae4d2')
            if use in ('meeting','council'):
                table(0,5.24,2.08,3.89,.86,wood)
                for s in (-1,1):
                    for j in range(3):
                        yy=4+j*1.2
                        b(s*1.51,yy,.08,.59,.66,.5,None,True)
                        spin(s*1.51,yy,.08,[(.34,0),(.33,.05),(.053,.09),(.053,.36)],INK,8)
                        pad(s*1.51,yy,.432,.64,.66,.148,'657694')
                        b(s*1.79,yy,.54,.108,.63,.628,INK,True)
                        pad(s*1.727,yy,.61,.105,.59,.531,'657694')
                        for offset in [-.326,.326]:
                            b(s*1.51,yy+offset,.487,.062,.044,.27,METAL)
                            b(s*1.51,yy+offset,.757,.45,.065,.057,INK)
                        b(s*.68,4+j*1.2,.865,.36,.49,.017,MILK)
                for y in (4.2,6.2):pendant(0,y,2.56,INK)
            else:
                for s in (-1,1):
                    for j in (0,1):
                        table(s*1.68,4.38+1.78*j,2.04,.78,.86)
                        for k in (-1,1):seat(s*1.68+k*.49,3.57+1.78*j,-1,'657694')
        elif use in ('cash','registry'):
            b(0,4.89,.08,5.88,1.02,1.02,wood,True)
            b(0,4.89,1.1,6.03,1.17,.091,'ddd6cd')
            panel(0,4.359,.21,5.68,.69,fascia)
            for j in (-1,0,1):
                x=j*1.96
                screen(x,4.99,1.19,.74)
                seat(x,6.14)
                b(x,4.48,2.63,1.96,.23,.46,fascia)
                num(j+2,x,4.336,2.729,.25)
                b(x,4.89,3.1,.053,.93,.42,METAL)
                b(x,4.466,2.54,1.88,.18,.066,LIGHT)
            for j in range(4):b((j-1.5)*1.96,4.81,1.19,.083,.91,1.49,INK,True)
        elif use in ('dispatch','support','newsroom','editing'):
            for s in (-1,1):
                table(s*1.83,4.59,3.29,1.11,.86,'353b40' if dark else WOOD)
                seat(s*1.83,5.62)
                for j in (-1,1):screen(s*1.83+j*.684,4.62,.86,1.22,'3f7089' if j==1 else '4b836d')
            if use in ('dispatch','editing'):
                for j in range(-2,3):
                    b(j*1.29,7.23,1.72,1.27,.12,.87,INK,True)
                    panel(j*1.29,7.14,1.77,1.17,.76,('3d687d','435566','3b7974')[j%3])
                    for k in range(5):
                        panel(j*1.29+(k-2)*.2,7.119,1.93,.111,.11+.08*((k+j)%5),'82b9be')
                for s in (-1,1):b(2.36*s,7.25,.08,.1,.14,1.68,METAL,True)
        elif use in ('ward','exam','lab'):
            if use=='lab':
                table(0,4.92,5.46,1.33,.96,'ddd6cd')
                b(0,4.92,.08,5.26,1.28,.79,'d6ddd8',True)
                for j in (-1,0,1):
                    b(j*1.74,4.47,.97,.79,.43,.088,INK)
                    for k in range(5):
                        spin(j*1.74+(k-2)*.146,4.46,1.058,[(.048,0),(.048,.24),(.025,.32),(0,.32)],('5b9b9a','a86b47','ad9965')[k%3],7)
                    b(j*1.74,5.227,.98,.89,.41,.68,'f6f4ee')
                    panel(j*1.74,5.005,1.19,.68,.34,'345b62')
            else:
                for s in ([-1,1] if use=='ward' else [-1]):
                    x=1.77*s
                    b(x,5.4,.08,1.39,2.91,.812,None,True)
                    b(x,5.4,.51,1.45,2.94,.12,'8198a4')
                    pad(x,5.4,.63,1.44,2.94,.225,'fcfaf2')
                    pad(x,5.01,.858,1.46,2.05,.112,'397880')
                    pad(x,6.46,.878,1.12,.68,.185,'e7ded4')
                    b(x,3.912,.57,1.48,.09,.51,'d6ddd8',True)
                    panel(x,3.853,.74,1.27,.19,accent)
                    for u in (-1,1):
                        for v in (-1,1):
                            xx,yy=x+u*.55,5.4+v*1.19
                            spin(xx,yy,.073,[(.11,0),(.11,.099),(.047,.139),(.047,.462)],INK,8)
                            b(x+u*.72,5.22+v*.88,.58,.05,.052,.58,METAL)
                    b(x,5.26,.263,.24,2.67,.184,METAL)
                    b(x,6.93,.18,1.58,.098,1.14,'d6ddd8',True)
                    for k in (-1,1):
                        b(x+k*.72,5.24,1.137,.057,1.94,.061,METAL)
                        b(x+k*.72,5.24,.973,.04,1.94,.045,METAL)
                    table(x+s*1.22,6.37,.73,.71,.97,'ddd6cd')
                    screen(x+s*1.22,6.39,.97,.64,'264049')
                if use=='exam':
                    table(1.81,4.62,2.28,1.11,.92,'ddd6cd')
                    screen(2.19,4.68,.92)
                    seat(1.83,5.65)
                    spin(-1.77,5,2.74,[(0,0),(.61,.038),(.61,.18),(.056,.28),(.056,.78)],MILK)
                else:
                    b(0,5.78,H-.12,.095,3.23,.12,METAL)
                    for j in range(8):b(.038*(j%2),6.11+j*.18,.57,.09,.18,2.85,'397880',True)

        elif use in ('equipment','stores','archive','lockers','workshop'):
            for s in (-1,1):
                x=s*2.39
                if use=='lockers':
                    for j in range(4):
                        xx=x+(j-1.5)*.729
                        b(xx,6.92,.08,.714,.83,2.31,'79868e',True)
                        panel(xx,6.476,.16,.638,2.17,'617884')
                        num(1+j+4*int(s>0),xx,6.456,1.57,.19)
                        for k in range(3):panel(xx,6.456,1.98+.087*k,.4,.04,INK)
                    table(x,4.3,2.64,.57,.59)
                elif use=='workshop':
                    b(x,5.96,.08,2.61,1.25,.92,accent,True)
                    b(x,5.96,1,2.76,1.42,.09,'808388')
                    for k in range(5):panel(x,5.31,.24+k*.167,2.42,.07,'a9b1b7')
                    for j in range(3):spin(x,6.01,1.09+j*.274,[(.42,0),(.51,.055),(.51,.21),(.27,.267),(.27,.029)],'25282c',14)
                    b(x,6.74,1.08,2.54,.18,1.62,'344453',True)
                else:
                    for j in range(4):
                        b(x,5.58,.16+j*.704,2.78,1.16,.082,wood,True)
                        for k in range(3):
                            u=x+(k-1)*.87
                            b(u,5.58,.253+j*.704,.809,.85,.562,'b28d60' if use!='equipment' else '526b72',True)
                            panel(u,5.129,.51+j*.704,.42,.18,'f5ebdb')
                    for j in (-1,1):b(x+j*1.364,5.07,.08,.087,.113,2.98,INK,True)
        elif use=='studio':
            b(0,7.92,.08,6.39,.34,3.27,'263a4d',True)
            for i in range(7):b((i-3)*.93,7.697,.11,.13,.15,3.17,accent)
            b(0,7.573,1.77,4.12,.119,1.08,INK)
            label(title,0,7.49,2.07,.078,LIGHT)
            b(0,6.26,.08,3.54,1.04,.98,accent,True)
            b(0,6.26,1.06,3.93,1.21,.13,'ddd6cd')
            panel(0,5.72,.19,3.39,.64,INK)
            for x0 in (-1.25,0,1.25):
                panel(x0,5.693,.29,.055,.41,LIGHT)
            for dx in (-.96,.96):
                b(dx,6.16,1.194,.52,.37,.018,MILK)
                seat(dx,7.19,1,'865353')
            for j in (-1,1):b(3.35*j,7.45,.17,.16,.26,3.1,'fff1cd')
            for s in (-1,1):
                x=s*2.26
                spin(x,3.88,.08,[(.45,0),(.44,.1),(.087,.16),(.087,1.37)],INK)
                b(x,3.88,.08,.38,.51,1.43,None,True)
                b(x,3.88,1.46,.61,1.05,.48,'232a31',True)
                panel(x,3.329,1.53,.49,.31,'405974')
                panel(x,3.319,1.65,.21,.054,LIGHT)
                for j in (-1,1):
                    b(x+j*.32,3.91,1.62,.09,.68,.133,METAL)
                b(x,4.54,1.56,.38,.32,.23,INK)
                b(x,3.88,1.96,.168,.15,.085,'bd4341')
                pendant(x,6.08,2.58,INK)
        elif use=='billiards':
            b(0,5.26,.075,3.48,1.72,.77,wood,True)
            b(0,5.26,.845,4.02,2.17,.17,WOOD,True)
            b(0,5.26,1.018,3.76,1.89,.023,'4d7452')
            for i in (-1,0,1):
                for j in (-1,1):spin(i*1.82,5.26+j*.91,1.041,[(.116,0),(0,.016)],INK)
                pendant(i*1.22,5.26,2.28,'315646')
            for j in range(7):spin((j-3)*.39,5.27+sin(j*4)*.53,1.05,[(.054,0),(.08,.071),(0,.142)],('efedda','aa4639','bd951d')[j%3])
        else:
            table(0,4.91,2.39,1.13,.58,WOOD)
            b(0,6.54,.08,3.32,.99,.44,'394348',True)
            b(0,6.95,.52,3.32,.19,.79,'577179',True)
            for i in range(-1,2):
                b(1.04*i,6.47,.52,1.006,.79,.16,'577179')
                b(1.04*i,6.79,.68,1.006,.23,.61,'7a7e76')
                spin(i*.59,4.91,.58,[(.09,0),(.106,.21),(.087,.21),(.087,.021)],MILK)
            pendant(0,4.91,2.28,'a1764b')
            b(3.57,5.14,.075,.64,3.92,.96,wood,True)
            b(3.57,5.14,1.035,.69,4.03,.076,'ddd6cd')
    pt,b,panel,spin,label,num,plant,seat,table,screen,lamp,pendant,pad=frame(0,0,0)
    b(0,7.69,.073,hall*2-.16,4.56,.014,'7f5436' if warm else '34353a')
    for s in (-1,1):
        lamp(s*1.93,7.52)
        b(s*2.78,9.838,.88,2.63,.12,2.06,'b9dbdf')
        b(s*2.78,9.76,2.34,2.66,.095,.095,INK)
        b(s*2.78,9.76,.84,.093,.095,2.14,INK)
    plant(-hall+.61,9.23,1.15)
    if programs[-1]=='archive':
        for i in range(4):
            x=-3.2+i*1.26
            b(x,8.44,.08,1.2,.91,2.57,wood,True)
            for j in range(5):
                panel(x,7.963,.185+j*.47,1.12,.428,'52606a')
                panel(x,7.943,.44+j*.47,.29,.058,MILK)
    elif programs[-1] in ('staff','lounge'):
        b(-.9,9.44,.08,5.14,.84,.94,WOOD,True)
        b(-.9,9.44,1.02,5.34,.96,.106,'ddd6cd')
        b(-2.76,9.43,1.13,.64,.57,.79,INK)
        panel(-2.76,9.115,1.44,.52,.25,'7b9c9d')
        table(-1.18,7.09,2.24,1.06,.89)
        for s in (-1,1):seat(-1.18+s*1.55,7.12)
    else:
        table(-.47,7.65,3.4,1.22,.88)
        for i in (-1,1):
            seat(-.47+i,8.91)
            seat(-.47+i,6.37,-1)
        if programs[-1]=='chief':screen(0,7.78,.88)
    layout_info=dict(halfHall=round(hall,3),depth=depth,split=round(split,3),rear=rear,rooms=layout)
    base=bake(m,half*2+.32,20.32,H,'civic',0)
    @lru_cache(None)
    def gain(p):
        x,y,z=[a/128 for a in p]
        outer=abs(x)>hall
        border=abs(abs(x)-hall)
        if outer:border=min(border,abs(y-split))
        elif abs(x-passage)>1.05:border=min(border,abs(y-rear))
        light=max((exp(-.49*((a-x)**2+(b-y)**2)) for a,b,h in lamps if abs(a-x)<3.2 and abs(b-y)<3.2),default=0)
        return (.86+.36*light+.08*outer)*(1-.23*exp(-border*3.8))
    def sample(p,c,key):
        if key in (LIGHT,'fff2c6','b9dbdf'):return c
        return tuple(min(255,round(a*gain(p))) for a in base(p,c,key))
    return m,sample,layout_info
