"""Single-storey playable office suites. One IPL origin per address.
Local axes in a room: X along the partition, +Y from door towards windows.
"""
from math import sin,cos,pi,exp
from functools import lru_cache
from architecture import lathe,bake
from details import chamber
from floorplans import plan_for,build_halls,court,cells,STEP
from frontage import sign
from materials import rgb
from streetfinish import digits

# The room suffixes remain stable when the floor plan changes.
PROGRAM={
 'city':'registry archive mayor council lounge court',
 'police':'intake briefing dispatch archive chief cells',
 'traffic':'registry theory dispatch intake lounge cells',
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
 'garage':'workshop lockers lounge stores meeting isolation',
 'pier':'stores meeting dispatch archive lounge isolation',
 'clubhouse':'lounge billiards meeting private staff isolation'
}
NAMES={
 'court':'Зал суда','cells':'КПЗ','isolation':'Изолятор',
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
LEGEND=dict(court='СУД',cells='КПЗ',isolation='ИЗОЛЯТОР',registry='ПРИЕМ',archive='АРХИВ',mayor='МЭР',council='СОВЕТ',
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
    envelopes=[]
    seed=list(PROGRAM).index(role)
    warm=role in ('city','clubhouse','taxiriver','psb','ozon','press')
    clinic=role=='hospital'
    dark=role in ('tbank','clubhouse','press','garage','pier')
    wood='624128' if warm or dark else 'a97c52'
    fascia='284039' if role=='bank' else INK if role in ('tbank','taxi','city','clubhouse') else accent
    layout_info=plan_for(role,PROGRAM[role].split(),NAMES)
    lamps=[]
    # Local orthonormal frames keep triangle winding identical on both sides.
    def frame(cx,cy,s):
        u,v=s or (0,1)
        def pt(x,y,z):
            return (cx+v*x+u*y,cy-u*x+v*y,3+z)
        def box(x,y,z,w,d,h,c,solid=False):
            a,f,t=pt(x,y,z)
            width,depth=(d,w) if u else (w,d)
            env['cube'](m,a,f,t,width,depth,h,c,solid)
            if c and width*depth*h>.044:
                envelopes.append((a-width/2,f-depth/2,t,a+width/2,f+depth/2,t+h))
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
                env['quad'](m,low[j-1],low[j],mid[j],mid[j-1],rgb(c,.74))
                env['quad'](m,mid[j-1],mid[j],top[j],top[j-1],rgb(c,.91))
                m.append(((top[j-1],top[j],pt(x,y,z+h+.017)),rgb(c),None))
        def seat(x,y,back=1,c='577179',width=.62):
            # Steel underframe, upholstered back and separate seat.
            box(x,y,.08,width*.82,.48,.46,None,True)
            for t in (-1,1):box(x+t*width*.38,y,.075,.049,.47,.39,INK)
            pad(x,y,.44,width,.57,.14,c)
            # A curved, tapered shell replaces the overlapping back panels.
            box(x,y+.26*back,.56,width,.124,.54,None,True)
            def ring(z,r):
                return [pt(x+back*i*width*r,y+back*(.26+j+.058*(z-.88)),z)
                        for i,j in ((-.49,-.096),(-.26,-.045),(.26,-.045),(.49,-.096),
                                    (.49,-.012),(.26,.052),(-.26,.052),(-.49,-.012))]
            lo,hi=ring(.565,.86),ring(1.108,1)
            for j in range(8):
                env['quad'](m,lo[j-1],lo[j],hi[j],hi[j-1],c if j in (1,2,3) else INK)
            for i in range(3):
                env['quad'](m,hi[i],hi[i+1],hi[6-i],hi[7-i],METAL)
            # The reverse has a contrasting stitched inset and an inset grip.
            for z0,z1,k,tone in ((.663,1.041,.21,c),(.963,.994,.135,INK)):
                env['quad'](m,*[pt(x-back*i*width,y+back*((.067 if tone==c else .082)+.26+.058*(z-.88)),z)
                                for i,z in [(-k,z0),(k,z0),(k,z1),(-k,z1)]],tone)
            for j in (-1,1):
                u=x+j*.238*width
                env['quad'](m,pt(u-.009,y+back*.177,.629),pt(u+.009,y+back*.177,.629),
                            pt(u+.009,y+back*.203,1.081),pt(u-.009,y+back*.203,1.081),'ac947b')
        def table(x,y,w,d,z=.87,c=WOOD):
            box(x,y,z-.09,w,d,.09,c,True)
            # Floating edge band under the work surface.
            for j in (-1,1):
                a=y+j*(d*.5-.044)
                env['quad'](m,pt(x-j*(w/2-.044),a,z-.09),pt(x+j*(w/2-.044),a,z-.09),
                            pt(x+j*(w/2-.044),a,z-.147),pt(x-j*(w/2-.044),a,z-.147),INK)
            panel(x,y-d/2-.012,z-.075,w-.044,.014,'b9996d')
            for i in (-1,1):
                box(x+i*(w*.5-.14),y,.079,.106,d-.18,z-.205,INK,True)
        def screen(x,y,z,w=1,keys=0):
            from workstation import workstation
            # Operator chairs are behind the counter (+Y). Rotate the whole set.
            def surface(points,color):
                env['quad'](m,*(pt(x-i,y-j,k) for i,j,k in points),color)
            def rect(i,j,k,*args):box(x-i,y-j,k,*args)
            workstation(rect,surface,0,0,z,w,seed+round(3*x+y),True,keys)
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

    build_halls(layout_info,frame,role,title,accent,seed,LEGEND)
    for item in layout_info['rooms']:
        use=item['use']
        local=frame(*item['door'],item['normal'])
        pt,b,panel,spin,label,num,plant,seat,table,screen,lamp,pendant,pad=local
        a=STEP/2
        finish='34353a' if use in ('studio','editing','training','private','briefing') else (
                'e0e0db' if clinic else 'c4bca1' if use in ('stores','equipment','workshop','lockers') else
                '7f5436' if warm or use in ('meeting','director','mayor','billiards') else 'deb98c')
        if use in ('cells','isolation'):
            finish='e0e0db' if role=='police' else '353b40' if role=='clubhouse' else 'c4bca1'
        b(0,a,0,STEP,STEP,.069,finish)
        if use in ('cells','isolation','court'):
            for s in (-1,1):
                for y in (2.31,6.961):lamp(s*2.054,y)
            if use=='court':court(local)
            else:cells(local,item,role)
            continue
        # Shallow back wall holds the windows, cable chase and built-in shelves.
        b(0,8.765,.068,STEP-.18,.672,H-.068,'ece2d1',True)
        # Window reveals, blinds, radiators and ceiling coves.
        b(0,8.34,.08,a*2,.104,.194,INK)
        for s in (-1,1):
            b(s*(a-.123),4.24,.072,.099,8.16,.143,wood)
            b(s*(a-.29),4.24,H-.214,.48,8.29,.203,'e5e0d4')
            b(s*(a-.57),4.24,H-.19,.067,8.19,.046,LIGHT)
            for y in (2.15,5.9):lamp(s*1.9,y,2.02)
        room_seed=seed*7+item['no']
        if use not in ('studio','archive','stores','equipment','editing','dispatch','workshop','lockers','meeting','council','theory','training','briefing'):
            b(0,8.344,.79,5.96,.18,2.26,'263a47')
            for j in range(-2,3):
                view='b9dbdf' if role in ('clubhouse','taxiriver','garage','ozon','alfa') else ('97b2ba','427188','677f8b')[room_seed%3]
                panel(j*1.149,8.23,.894,1.094,2.05,view)
                b(j*1.149,8.195,2.41,1.16,.066,.056,MILK)
            b(0,8.149,.788,6.27,.53,.095,'ddd6cd')
            for j in range(2+room_seed%6):b(0,8.11,2.936-j*.075,5.92,.103,.047,'c5c3b5')
            b(0,8.118,.21,3.37,.18,.45,'d2d1c8',True)
            for j in range(15):panel((j-7)*.219,8.006,.24,.048,.37,'838987')
            plant(-2.59,7.44,1.07)
        else:
            b(0,8.32,.08,a*2-.22,.18,H-.13,INK if use in ('studio','editing') else '849591')
            if use in ('studio','archive','stores','equipment','editing'):
                for j in range(-9,10):b(j*.421,8.18,.12,.13,.15,H-.26,'4b4643' if dark else METAL)
        chamber(local,
                lambda *v:env['quad'](m,*v),a,use,accent,room_seed,role)
        # The approach from each doorway stays clear to a depth of 2.65 m.
        if use in ('director','consult','intake','business','mayor','private','chief'):
            executive=use in ('director','mayor','private','chief')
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
            # A pen tray, inset drawer faces and horizontal pull handles.
            b(-.534,4.846,.886,.499,.103,.018,INK)
            b(-.549,4.843,.908,.338,.024,.024,'b9996d')
            for side in (-1,1):
                for j in range(3):
                    cy=5.08+j*.816
                    env['quad'](m,*[pt(side*3.107,cy-side*t,z) for t,z in
                                      ((-.392,.193),(.392,.193),(.392,.845),(-.392,.845))],wood)
                    b(side*3.088,cy,.73,.044,.279,.036,METAL)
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
                screen(x,4.92,1.19,.74)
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
                for j in (-1,1):screen(s*1.83+j*.684,4.62,.86,1.22,.684 if j==1 else None)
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
                    for edge in (-1,1):
                        for y in (4.29,5.69):
                            b(x+edge*.738,y,.73,.038,.045,.453,METAL)
                        b(x+edge*.738,4.99,1.163,.055,1.46,.047,MILK)
                    for y in (4.125,4.191):
                        b(x,y,.978,1.295,.021,.012,'a8c6ce')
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
                    screen(x+s*1.22,6.39,.97,.64)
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
            for j in range(7):spin((j-3)*.39,5.27+sin(j*4)*.53,1.041,[(.019,0),(.059,.024),(.081,.064),(.081,.096),(.059,.136),(0,.16)],('efedda','aa4639','bd951d')[j%3],10)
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
    # Wall falloff follows each wing rather than an enclosing rectangular shell.
    from floorplans import cull_hidden
    cull_hidden(m,envelopes)
    base=bake(m,92,92,H,'civic',0)
    @lru_cache(None)
    def gain(p):
        x,y,z=[a/128 for a in p]
        from floorplans import ORIGIN
        border=min(abs(x%STEP-STEP/2),abs((y-ORIGIN)%STEP-STEP/2))
        light=max((exp(-.49*((a-x)**2+(b-y)**2)) for a,b,h in lamps if abs(a-x)<3.2 and abs(b-y)<3.2),default=0)
        return (.92+.35*light)*(1-.23*exp(-border*3.8))
    def sample(p,c,key):
        if key in (LIGHT,'fff2c6','b9dbdf'):return c
        return tuple(min(255,round(a*gain(p))) for a in base(p,c,key))
    return m,sample,layout_info
