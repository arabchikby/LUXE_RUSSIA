"""Ground plans. Rows run from street to rear. Letters are occupied public spaces.
Digits give the existing room number suffix. One edge = 9.2 m.
"""
from collections import deque

STEP=9.2
ORIGIN=-5.4
DIRECTIONS=((0,1),(1,0),(-1,0),(0,-1))
# H is always the arrival space. Each of the other halls has its own fit-out.
PLANS={
 'city':('Судебное крыло', ['.1H2.','3GGA4','.56..']),
 'police':('Дежурная часть', ['1H5.','2DD3','.4D6']),
 'traffic':('Экзаменационный центр', ['.1H2','..T3','6TT.','.54.']),
 'hospital':('Приёмное отделение', ['.1H4.','2MMM3','..5..']),
 'rescue':('Пожарное депо', ['1H.R4','2RRR.','.3.5.']),
 'press':('Новостной центр', ['1H3.','.BB2','.45.']),
 'bank':('Операционный зал', ['1H2','3S4','.5.']),
 'alfa':('Галерея частных клиентов', ['.H12','3PPP','.P45']),
 'vtb':('Корпоративное крыло', ['.2H.','4SSF','.3F1','..5.']),
 'tbank':('Центр поддержки', ['1H..','2KK3','..K4','..5.']),
 'ozon':('Павильон выдачи', ['1H.','2CC','4CC','.53']),
 'psb':('Деловой центр', ['.1H2','3FS.','.54.']),
 'mts':('Салон обслуживания', ['..H1','2KK3','.54.']),
 'taxi':('Водительская', ['1H3','2T.','.T4','.5.']),
 'taxiriver':('Речная станция', ['1H.','2L3','5L4']),
 'taxidock':('Смена порта', ['.H2..','1WWW5','.34..']),
 'garage':('Ремонтный бокс', ['1H2.','3WW4','.5W.','..6.']),
 'pier':('Складской терминал', ['.1H.','2WW3','.4W.','.6W5']),
 'clubhouse':('Клубный зал', ['2H1.','.LL3','4L5.','.6..'])
}
HALLS={'H':'Вход','G':'Галерея','A':'Судебный холл','D':'Дежурная часть','T':'Инструктаж',
       'M':'Пост медсестры','R':'Сбор смены','B':'Аппаратная','S':'Операционный зал','P':'Гостиная',
       'F':'Деловой холл','K':'Самообслуживание','C':'Выдача','L':'Зона отдыха','W':'Мастерская'}

def plan_for(role,uses,names):
    title,rows=PLANS[role]
    dx=rows[0].index('H')
    cells={(x-dx,y):c for y,row in enumerate(rows) for x,c in enumerate(row) if c!='.'}
    def xy(key):
        return [round(STEP*key[0],3),round(ORIGIN+STEP*key[1],3)]
    def around(v):
        for i,j in DIRECTIONS:yield (v[0]+i,v[1]+j)
    routes={(0,0):[(0,0)]}
    queue=deque(routes)
    while queue:
        u=queue.popleft()
        for v in around(u):
            if v not in routes and cells.get(v) in HALLS:
                queue.append(v)
                routes[v]=routes[u]+[v]
    assert set(routes)=={k for k,c in cells.items() if c in HALLS},(role,cells)
    halls=[dict(grid=k,center=xy(k),use=cells[k],name=HALLS[cells[k]],route=[xy(p) for p in route])
           for k,route in routes.items()]
    rooms=[]
    for i,use in enumerate(uses,1):
        found=[k for k,c in cells.items() if c==str(i)]
        assert len(found)==1,(role,i,found)
        k=found[0]
        possible=[v for v in around(k) if v in routes]
        assert possible,(role,k,use)
        # Prefer the quiet end of a corridor for interview and staff areas.
        v=sorted(possible,key=lambda q:len(routes[q]),reverse=use in ('cells','isolation','chief','staff','archive','director'))[0]
        u,t=k[0]-v[0],k[1]-v[1]
        x,y=xy(k)
        door=[round(x-u*STEP*.5,3),round(y-t*STEP*.5,3)]
        route=[xy(z) for z in routes[v]]+[door,[round(door[0]+2.26*u,3),round(door[1]+2.26*t,3)]]
        rooms.append(dict(no=i+100,use=use,name=names[use],grid=k,center=[x,y],normal=[u,t],door=door,route=route))
    return dict(title=title,step=STEP,halls=halls,rooms=rooms)


def court(frame):
    _,b,p,spin,label,_,_,seat,table,_,_,_,pad=frame
    oak,gold,ink,velvet='624128','d2b782','282b31','7d393c'
    # A raised bench with a shallow step at either end, separated advocates' desks
    # and a centre aisle between the public benches.
    b(0,7.663,.069,7.24,2.59,.185,oak,True)
    for s in (-1,1):
        b(s*3.125,6.147,.071,.958,.441,.089,oak,True)
        b(s*2.994,7.04,.256,.117,1.28,.917,oak,True)
        b(s*2.994,7.04,1.172,.155,1.356,.067,gold)
        table(2.64*s,4.669,2.14,.887,.958,oak)
        b(2.64*s,4.257,.261,2.073,.099,.564,oak)
        p(2.64*s,4.185,.706,1.966,.039,gold)
        b(s*2.64,4.576,.965,.576,.389,.03,'f2e8d6')
        seat(2.64*s,3.784,-1,velvet)
        for y in (1.18,2.549):
            x=s*2.393
            b(x,y,.074,2.875,.593,.424,oak,True)
            pad(x,y,.499,2.911,.62,.109,velvet)
            b(x,y-.281,.554,2.93,.123,.519,oak,True)
            b(x,y-.285,1.071,2.971,.145,.044,gold)
            for i in (-1,1):b(x+i*1.4,y,.587,.111,.576,.274,oak)
        for j in range(5):
            b(s*(1.79+j*.507),8.746,.096,.434,.21,3.243,oak)
        # Book-matched wainscoting, pilasters and ribbed sconces.
        b(s*4.452,4.51,.076,.104,8.809,1.147,oak)
        b(s*4.387,4.51,1.201,.153,8.84,.071,gold)
        for i in range(6):
            yy=.93+1.443*i
            b(s*4.396,yy,.108,.056,1.373,.987,'976635')
            b(s*4.344,yy,1.296,.12,.143,2.208,oak)
            if i%2:
                b(s*4.217,yy,1.713,.206,.299,.861,ink)
                b(s*4.102,yy,1.801,.114,.264,.682,'fff1cd')
        for j in range(3):
            b(s*2.055,4.548,.959+j*.037,.314,.449,.036,(ink,velvet,'eadfc2')[j])
            b(s*2.64,4.489+j*.058,1.003,.283,.016,.012,'916c45')
        b(s*3.118,4.663,.965,.189,.162,.156,ink)
        for j in range(3):b(s*3.118+j*.052,4.663,1.12,.021,.02,.14+.043*j,gold)
        # Flag stands and pleated panels on the rear wall.
        x=s*2.497
        spin(x,8.24,.256,[(.267,0),(.236,.062),(.032,.151),(.032,2.964),(0,3.085)],gold,9)
        for i in range(5):
            for j,col in enumerate(('b13a38','284f88','f4f4ea')):
                p(x+s*(.118+i*.174),8.175+.051*(i%2),1.244+j*.548,.214,.553,col)
        for j in (-1,1):
            b(s*3.909,4.4+j*1.91,3.401,.096,.116,.119,ink)
            b(s*3.909,4.4+j*1.91,2.957,.456,.42,.451,ink)
            p(s*3.909,4.16+j*1.91,3.04,.311,.214,'fff1cd')
    b(0,6.784,.256,5.47,.782,1.013,oak,True)
    b(0,6.784,1.262,5.713,.94,.116,'976635')
    for i in range(-2,3):
        p(i*1.063,6.372,.368,.954,.811,gold)
        p(i*1.063,6.345,.391,.907,.759,oak)
    for x in (-1.53,0,1.53):
        b(x,7.814,.266,.798,.747,.478,ink,True)
        b(x,8.111,.71,.799,.152,.948 if x else 1.346,velvet,True)
        b(x,6.722,1.383,.176,.171,.041,ink)
        b(x,6.722,1.422,.025,.025,.277,gold)
        b(x,6.722,1.681,.068,.153,.076,ink)
    b(0,8.799,.1,3.16,.292,3.28,'3e3430')
    p(0,8.613,2.02,2.795,1.142,gold)
    p(0,8.596,2.058,2.72,1.068,'333b42')
    label('СУД',0,8.564,2.346,.09,gold)
    # Lectern leaves the central passage clear up to the hearing area.
    b(0,5.591,.079,.787,.654,1.03,oak,True)
    b(0,5.591,1.104,.922,.746,.105,'976635',True)
    p(0,5.235,.357,.073,.529,gold)

def cells(frame,item,role):
    _,b,p,spin,label,num,_,seat,table,screen,_,_,pad=frame
    # Front corridor and the accessible holding areas beyond. No teleports within.
    public=item['use']=='cells'
    count={'police':3,'traffic':2,'garage':1,'pier':2,'clubhouse':1}[role]
    tone={'police':'41586c','traffic':'455e57','pier':'405868','garage':'754637','clubhouse':'624128'}[role]
    steel='303c43'
    width={'garage':5.8,'clubhouse':4.72}.get(role,8.866/count)
    offset={'garage':-1.41,'clubhouse':1.892}.get(role,0)
    front={'police':4.373,'traffic':4.821,'garage':3.67,'pier':3.514,'clubhouse':4.28}[role]
    end=8.861
    item['zones']=[]
    # Service trunking, fittings and distinct wall construction in each block.
    wall='62829b' if public else 'bb5b39' if role=='clubhouse' else '79868e'
    for s in (-1,1):
        b(s*4.438,4.591,.084,.09,8.956,1.466,wall)
        b(s*4.379,4.591,1.536,.119,8.956,.069,tone)
        b(s*4.208,4.539,3.163,.106,8.998,.114,steel)
        for j in range(5):b(s*4.333,1.082+1.716*j,3.131,.321,.094,.178,'7d8386')
    b(0,front-.41,3.344,9.025,.084,.126,steel)
    if role=='garage':
        b(3.013,5.033,.069,2.088,.937,1.007,tone,True)
        for i in range(5):p(3.013,4.542,.229+.174*i,1.98,.055,'a3acaa')
        b(3.013,5.033,1.07,2.142,1.019,.081,'353b40')
    if role=='clubhouse':
        table(-2.587,3.789,2.16,1.083,.912,'624128')
        seat(-2.61,4.798,1,'865353')
        b(-2.312,3.711,.915,.424,.374,.039,'e3d9b8')
        spin(-3.296,3.812,.916,[(.171,0),(.178,.041),(.033,.061),(.033,.494),(.292,.516),(.213,.711),(0,.711)],'bf9655',8)
    if role=='pier':
        for i in range(15):p((i-7)*.572,front-.154,2.498,.276,.102,'e3ae53')
    if role=='traffic':
        for s in (-1,1):
            b(s*3.464,front-.138,2.724,.968,.146,.45,steel)
            for i in range(4):p(s*3.464,front-.239,2.794+i*.083,.752,.034,'aabaac')
    for i in range(count+1):
        x=offset+width*(i-count*.5)
        b(x,(front+end)/2,.073,.142,end-front,3.427,'bb5b39' if role=='clubhouse' else '849591',True)
        b(x,front,.074,.218,.21,3.44,steel,True)
    for j in range(count):
        x=offset+(j-(count-1)/2)*width
        # Unobstructed passage and continuous collision only under the rail sections.
        door=x+(.273 if count>1 else .369)
        for lo,hi in ((x-width/2,door-.721),(door+.721,x+width/2)):
            mid=(lo+hi)/2
            b(mid,front,.077,hi-lo,.106,2.417,None,True)
            for h in (.142,1.057,2.381):
                b(mid,front,h,hi-lo,.127,.083,steel)
            n=max(1,round((hi-lo)/.166))
            for k in range(n):
                b(lo+(k+.5)*(hi-lo)/n,front,.156,.042,.058,2.279,steel)
        b(x,front,2.44,width,.158,1.066,tone,True)
        b(x,front-.1,2.473,width,.071,.068,'bdac7c')
        for k in (-1,1):b(door+k*.723,front,.077,.089,.166,2.395,steel,True)
        num(j+1,door,front-.126,2.747,.403)
        b(x,8.627,.104,width-.169,.166,2.997,'bfc2c3' if not public else 'd6ddd8')
        b(x,8.504,2.09,1.591,.092,.799,steel)
        p(x,8.427,2.142,1.464,.694,'a0b8bc')
        for k in range(-3,4):p(x+.194*k,8.404,2.118,.043,.739,steel)
        u=x-width/2+.617
        b(u,7.159,.125,.961,2.408,.285,steel,True)
        pad(u,7.159,.408,.982,2.412,.171,'7a7e76' if public else '989274')
        pad(u,7.993,.591,.78,.49,.135,'d5bb92')
        for k in (-1,1):b(u,7.159+k*1.093,.068,.86,.113,.106,steel)
        if count<3:
            b(x+width*.5-.387,7.39,.079,.57,1.983,.42,'976635',True)
            b(x+width*.5-.134,7.39,.478,.11,1.987,.392,tone)
        b(x,6.746,3.39,1.253,.392,.13,steel)
        b(x,6.746,3.281,1.172,.314,.114,'fff1cd')
        # Shallow washstand, tap and a towel on the far wall, outside the route.
        a=x+.449 if count==3 else x+.417
        b(a,8.011,.08,.193,.192,.735,steel,True)
        b(a,8.011,.816,.662,.571,.152,'d6ddd8',True)
        b(a,8.011,.974,.495,.355,.018,'74898d')
        b(a,8.204,.961,.039,.039,.231,'aab9b9')
        b(a,8.131,1.192,.039,.185,.031,'aab9b9')
        b(a,8.499,1.348,.671,.083,.509,steel)
        p(a,8.44,1.383,.594,.432,'9fbbc3')
        b(u,6.596,.587,.979,.72,.065,tone)
        b(u,6.293,.656,.957,.04,.015,'d9d4bc')
        for i in (-1,1):
            b(x+i*(width/2-.131),7.276,.091,.099,2.89,1.213,wall)
        b(x,front-.161,3.297,width-.372,.188,.117,steel)
        p(x,front-.269,3.314,width-.541,.074,'fff1cd')
        item['zones'].append(dict(name=('Камера ' if public else 'Отсек ')+str(j+1),
                                  local=[round(door,3),round(front+1.301,3)],front=front,
                                  bounds=[round(x-width/2,3),round(x+width/2,3)]))
    if public:
        x=-3.07 if role=='police' else 3.07
        table(x,1.527,2.22,.885,.914,'849591')
        screen(x,1.604,.919,.817)
        seat(x,2.456,1,'657694')
        for i in range(3):b(x+.676,1.462,.92+i*.04,.396,.29,.037,(tone,'e1e4de',steel)[i])
    elif count==1:
        x=3.079 if role=='garage' else -2.61
        for i in range(4):
            z=.178+.694*i
            b(x,7.021,z,2.262,1.121,.089,steel,True)
            for s in (-1,1):
                b(x+s*.524,7.021,z+.095,.953,.89,.507,'a27c51' if role=='garage' else '80553f',True)
                p(x+s*.524,6.551,z+.301,.337,.155,'d3c8aa')
        for s in (-1,1):b(x+s*1.097,6.481,.07,.085,.098,2.951,steel,True)


def build_halls(plan,frame,role,title,accent,style,legend):
    _,b,p,spin,label,num,plant,seat,table,screen,lamp,pendant,pad=frame(0,0,0)
    wood='624128' if role in ('city','clubhouse','bank','psb','alfa') else '976635'
    ink='263541'
    light='fff1cd'
    industrial=role in ('rescue','garage','pier','taxidock')
    shell='bb5b39' if industrial else 'd6ddd8' if role=='hospital' else 'ece2d1'
    all_cells=plan['halls']+plan['rooms']
    bygrid={r['grid']:r for r in all_cells}
    portals={tuple(r['door']):r for r in plan['rooms']}
    drawn=set()
    for item in all_cells:
        x,y=item['center']
        is_hall='no' not in item
        b(x,y,-.214,STEP,STEP,.214,'b7b8ad',True)
        b(x,y,3.52,STEP,STEP,.184,'f5f2e7',True)
        if is_hall:
            b(x,y,0,STEP,STEP,.067,'7f5436' if item['use'] in 'GPL' else 'c4bca1' if industrial else 'e0e0db')
        for u,v in DIRECTIONS:
            neighbor=bygrid.get((item['grid'][0]+u,item['grid'][1]+v))
            door=(round(x+4.6*u,3),round(y+4.6*v,3))
            if door in drawn:continue
            drawn.add(door)
            portal=portals.get(door)
            gallery=is_hall and neighbor and 'no' not in neighbor
            half=1.126 if portal else (2.86 if item['use'] in 'SLPM' or neighbor['use']=='M' else 1.626) if gallery else 0
            axis=frame(*door,(u,v))
            part=axis[1]
            for lo,hi in ([(-4.6,-half),(half,4.6)] if half else [(-4.6,4.6)]):
                mid=(lo+hi)/2
                part(mid,0,0,hi-lo,.18,3.52,shell,True)
                part(mid,0,.07,hi-lo,.237,.142,ink)
                if is_hall:
                    part(mid,0,3.232,hi-lo,.296,.227,accent if industrial else 'd8d6ca')
            if half:
                z=2.958 if gallery else 2.629
                part(0,0,z,half*2,.18,3.52-z,shell,True)
                part(0,0,z-.114,half*2+.14,.263,.116,ink,True)
                for s in (-1,1):part(s*(half-.04),0,.069,.095,.264,z-.174,ink if gallery else wood,True)
                if gallery:
                    part(0,0,z-.144,half*1.963,.192,.034,light)
                else:
                    # Direct the sign out into the adjacent hall.
                    assert portal['normal']==[u,v]
                    part(0,-.153,2.72,2.536,.104,.522,ink)
                    axis[5](portal['no'],-.886,-.227,2.866,.231)
                    word=legend[portal['use']]
                    axis[4](word,.298,-.232,2.871,min(.035,1.643/(6.4*len(word))),light)
                    part(0,-.23,2.731,2.517,.062,.039,accent)
                    part(-1.676,.172,.09,1.044,.072,2.413,wood)
                    part(-2.01,.242,1.144,.216,.096,.051,'c79e58')
            elif is_hall and not (item['use']=='H' and v==-1):
                # Framed niche with a bench, display wall, storage or service windows.
                dressing(axis,item['use'],style+u+v*3,accent,role)
        if not is_hall:continue
        code=item['use']
        for i in (-1,1):
            for j in (-1,1):
                lamp(x+i*2.174,y+j*2.234,1.772)
        # Keep cardinal axes unoccupied. Furnish corners of each public space.
        if code=='H':
            entrance(frame(x,y,0),role,title,accent,style)
        else:
            hall_fit(frame(x,y,0),item,accent,style,role)
    return bygrid

def entrance(f,role,title,accent,seed):
    _,b,p,spin,label,num,plant,seat,table,screen,lamp,pendant,pad=f
    ink='223139'
    warm=role in ('city','psb','bank','alfa','clubhouse','taxiriver')
    banks=role in ('bank','alfa','vtb','tbank','mts','ozon','psb')
    # The way back is identifiable from either wing.
    b(0,-4.473,.074,2.93,.069,2.65,'7695ab')
    b(0,-4.371,2.731,3.004,.221,.411,ink)
    # The exit sign faces north, towards arriving players returning from a room.
    for i in (-1,1):
        b(i*1.481,-4.407,.077,.087,.172,2.676,ink)
        b(i*.14,-4.292,.894,.052,.065,.581,'d1b17f')
    b(0,-3.319,.074,3.324,2.219,.015,'34353a')
    # Offset reception desk, with a physical return on selected sites.
    s=-1 if role in ('city','police','vtb','taxiriver','clubhouse','garage','alfa','rescue','bank') else 1
    x=s*2.457
    industrial=role in ('garage','pier','taxidock','rescue')
    finish='624128' if warm else '79868e' if industrial else 'ddd6cd'
    b(x,1.551,.076,2.82,.873,.991,finish,True)
    b(x,1.551,1.068,2.968,.986,.094,'353b40' if warm else 'ddd6cd',True)
    p(x,1.087,.217,2.719,.725,accent if role!='city' else ink)
    if warm:
        for j in range(14):p(x+(j-6.5)*.191,1.063,.241,.056,.665,'be8965')
    if role in ('police','traffic','hospital','pier','garage'):
        for i in (-1,1):
            b(x+i*1.359,1.173,1.163,.084,.198,1.722,ink)
            b(x+i*.954,1.163,1.712,.789,.087,.083,ink)
        b(x+s*1.207,2.568,.091,.411,1.191,1.03,finish,True)
    p(x,1.044,.945,2.825,.042,'fff1cd')
    screen(x+s*.58,1.609,1.163,.759)
    seat(x,2.764)
    for j in range(3):
        b(x-s*.69,1.348,1.166+.038*j,.439-j*.034,.317,.037,('865353','ddded6',ink)[j])
    b(x,1.251,2.682,3.863,.194,.663,ink)
    for k in (-1,1):b(x+k*1.36,1.253,3.327,.041,.041,.194,'838b8f')
    label(title,x,1.13,2.848,min(.057,3.653/(len(title)*6.46)),'fff1cd')
    b(x,1.123,2.683,3.829,.041,.041,accent)
    if banks:
        # Separate cash point and receipt slot outside the return path.
        for i in range(2 if role in ('bank','vtb','mts') else 1):
            u=-s*(2.28+i*1.187)
            b(u,2.796,.069,1.109,.813,2.131,ink,True)
            b(u,2.796,2.19,1.133,.853,.237,accent)
            p(u,2.367,1.214,.858,.642,'527c8f')
            b(u,2.247,1.053,.861,.331,.117,'adb5b5')
            p(u,2.36,.799,.426,.061,'76c786')
            for j in range(4):p(u,2.341,1.334+.117*j,.527-j*.064,.035,'c5e5dc')
    elif role in ('police','traffic','taxi','taxiriver','taxidock','rescue','garage','pier'):
        b(-x,2.784,.074,2.499,.619,2.07,'79868e',True)
        for i in range(4):
            u=-x+(i-1.5)*.604
            p(u,2.449,.126,.579,1.953,ink)
            num(i+1,u,2.404,1.579,.259)
            for k in range(3):p(u,2.41,.307+k*.082,.281,.03,'a9b7b5')
    else:
        for i in (-1,1):seat(-x+i*.51,2.839,1,'577179',.935)
        table(-x,1.878,1.828,.637,.539,'976635')
        b(-x,1.881,.542,.492,.313,.036,'f4eada')
    plant(-s*3.21,-2.672)
    if warm:
        for j in (-1,1):pendant(j*1.294,-1.392,2.584,'ae8859')
    elif industrial:
        for j in range(3):b(0,-3.267+j*3.221,3.278,8.94,.176,.224,ink)
    else:lamp(0,-1.413,2.51)

def dressing(f,code,seed,accent,role):
    _,b,p,spin,label,num,*_=f
    width=4.42
    col='624128' if code in 'LGPA' else '263843'
    b(0,-.179,.864,width,.132,1.937,col)
    if code in 'DTSFKBM':
        p(0,-.276,1.062,4.079,1.572,'264653')
        for i in range(5):
            p(-1.748,-.316,1.176+.283*i,.436,.142,accent)
            p(.284,-.32,1.22+.283*i,2.196+.124*((seed+i)%4),.055,'add9d8')
    else:
        for i in range(-6,7):
            p(i*.309,-.271,.911,.167,1.783,'976635' if code in 'LGPA' else accent)
        p(0,-.289,1.65,4.37,.065,'fff1cd')

def hall_fit(f,item,accent,style,role):
    _,b,p,spin,label,num,plant,seat,table,screen,lamp,pendant,pad=f
    code=item['use']
    ink='303941'
    oak='976635'
    sign=1 if (sum(item['grid'])+style)%2 else -1
    # A different silhouette on either side of the main pedestrian line.
    x=sign*2.465
    if code in 'DMB':
        table(x,1.921,2.758,1.065,.961,'ddd6cd' if code=='M' else '849591')
        b(x,1.547,.216,2.593,.289,.63,accent)
        screen(x,1.926,.964,.919)
        seat(x,3.021)
        if code=='M':
            p(x,1.384,.399,.469,.117,'fff1cd')
            p(x,1.369,.221,.117,.469,'fff1cd')
        else:
            b(x,3.617,1.487,2.336,.184,1.31,ink,True)
            for i in range(7):p(x+(i-3)*.291,3.493,1.612,.182,.104+(i*3%7)*.136,'7bb3bd')
            for i in (-1,1):b(x+i*.954,3.62,.08,.113,.165,1.47,ink,True)
    elif code in 'WCR':
        for j in range(3):
            b(x,2.598,.131+j*.742,2.735,1.384,.094,ink,True)
            for i in (-1,0,1):
                b(x+i*.837,2.602,.227+j*.742,.796,1.122,.581,'a17b52' if code!='R' else '8b4b32',True)
                p(x+i*.837,2.013,.451+j*.742,.389,.146,'e8dccb')
        for i in (-1,1):b(x+i*1.303,1.997,.079,.09,.094,2.68,'bf7738',True)
    elif code in 'PSFK':
        table(x,2.417,2.421,1.14,.892,oak)
        screen(x+.462,2.548,.896,.816)
        if code in 'PS':
            seat(x,3.479)
            seat(x,1.343,-1)
        else:
            for j in range(2):b(x-.81,2.337,.899+j*.076,.54,.34,.074,accent if j else ink)
    elif code=='G':
        # Exhibition vitrine and stone plinth.
        b(x,2.617,.077,2.776,1.498,.693,'353b40',True)
        for j in range(7):b(x+(j-3)*.339,2.569,.771,.32,.872,.198+(j*7%5)*.132,'e2d9bc')
        b(x,2.567,1.694,2.831,1.462,.059,'65828b',True)
        for i in (-1,1):b(x+i*1.338,1.935,.752,.056,.069,.967,'bea471')
    else:
        for i in (-1,1):seat(x+.53*i,2.776,1,'865353' if code=='A' else '577179',.993)
        table(x,1.696,2.102,.669,.541,oak)
        if code=='L':pendant(x,1.7,2.321,accent)
    if code in 'WR':
        b(-x,-2.444,.07,1.782,1.147,.23,oak,True)
        b(-x,-2.444,.31,1.667,1.074,1.033,'79868e',True)
        for i in (-1,1):p(-x+i*.572,-3.001,.315,.083,1.013,'cf934a')
    else:
        b(-x,-2.881,.076,2.671,.848,.459,oak,True)
        b(-x,-3.236,.528,2.67,.131,.529,ink,True)
        for i in (-1,0,1):b(-x+i*.863,-2.817,.531,.838,.681,.126,'577179')
    for s in (-1,1):
        b(s*1.069,0,.073,.039,8.988,.015,accent)
    if code in 'GA':pendant(0,0,2.867,'c7a26a')


def cull_hidden(mesh,solids):
    """Cull buried flat faces only. Retain every collision triangle."""
    import numpy as np
    # Project the entire triangle a fraction of a millimetre out of its own
    # surface. Discard it only when another opaque box contains all 3 points.
    vertices=np.asarray([tri for tri,c,k in mesh])
    lo,hi=vertices.min(1),vertices.max(1)
    normals=np.cross(vertices[:,1]-vertices[:,0],vertices[:,2]-vertices[:,0])
    flat=(hi-lo<1e-7).sum(1)==1
    delta=np.sign(normals)*.00025
    lo+=delta
    hi+=delta
    boxes=np.asarray(solids)
    hidden=np.zeros(len(mesh),dtype=bool)
    for axis in range(3):
        ids=np.where(flat & (abs(normals[:,axis])>1e-9))[0]
        for start in range(0,len(ids),512):
            idx=ids[start:start+512]
            test=(lo[idx,axis,None]>boxes[:,axis]+.00001)&(hi[idx,axis,None]<boxes[:,axis+3]-.00001)
            for k in ((axis+1)%3,(axis+2)%3):
                test&=lo[idx,k,None]>=boxes[:,k]-1e-7
                test&=hi[idx,k,None]<=boxes[:,k+3]+1e-7
            hidden[idx]=test.any(1)
    mesh[:]=[(tri,None if hidden[i] else c,k) for i,(tri,c,k) in enumerate(mesh)
             if k is not None or not hidden[i]]
