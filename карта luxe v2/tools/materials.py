"""Names from the v1.0 Android gta3 texture database. Periods in metres."""
TABLE={}
def material(name,period,colors,base='ffffff',gain=.25):
    for c in colors.split():
        TABLE[c]=(name,period,bytes.fromhex(base),gain)

material('sw_grass01',4.3,'758658','dee9d6',0)
material('grass_tile',6.2,'66804c','ebf1de',.03)
material('Grass_128HV',10,'498451 428653 498969','dcf4da',.14)
material('asf2',11.5,'494e55 62656a','b9bdc4',.04)
material('FloorsR77',3,'aca99e ada696 aeaaa3 c5bba3 c7bca6','efeee8',.04)
material('FLOOR1',3.2,'b6b3a7','f6f5ef',.08)
material('im_concrete17',6,'939798 8d8e8c 827766 796e5c 8d9299','d3d4d6')
material('wall_bricks02',5,'a25842 b28f72 a28878 985037')
material('brick_white',3,'cdaf89 d0c2b4 b8bfb6 e1cead b4c0c7 d9ae73 d9d4c5','fffaf8',.63)
material('siding_brown',2.6,'ad8051','ffead9',0)
material('wall_clean',4,'b5b6b7','fffefa',0)
material('swnjrooftop1',6,'636b75')
material('roof_schiffer_01',4,'697482 824e43 56656b','ffffff',.53)
material('Roofing',3.2,'758198')
material('bark1',2,'72563b','c6b094')
material('htswood_d',2.5,'a97c52 80553f b49572 876b50 9a6846 905c3a 865437 a76f40 c7aa87','fff6ed',.24)
material('LOVE_woodfloor',4.5,'e3b389','e8ceae',.15)
material('am_ap_concreteslabs',4,'808388','e4e5e0')
material('FloorsR27',2.7,'667d9c')
material('ws_white_wall1',3,'e0dbcc ece2d1 decfbe d6ddd8','fff8ee',.49)
material('fabric_6',1.5,'b79070 7a7e76 577179 b5a488','ffe2cb',.3)
material('okno_1',0,'425765 55707b 677f8b ccb885','bcd2e1',.45)
material('door_wood_room',0,'b07044','fff4e5',.09)
material('wall_fabric',1.5,'397880 865353 657694 4d7452 ad713c f4eade 95827a','fff8e6',.88)
material('wood_house_bl',3.1,'647ba3')
material('Plasterblu',4,'387575','ecffee')
material('wall_02',4,'a14428')
material('concrete_3',4,'c4bca1 b7b8ad')
material('garplaster',5,'e3d6bf ddab87','fff7e8',.62)
material('htswood_d',3,'744833')
material('leather_white',1.2,'e7ded4 fcfaf2','fff9eb',.42)
material('tree_branches44',0,'cfe9a3 b3d998 9ab993','f0f6da',.52)
material('birch',0,'e2e6ac','dde9c4',.38)
# Leaf clusters use a full alpha-tested bitmap per branch, in metres for bark.
material('newtreeleaves128',0,'95b66d bbd58c 758e5a c8d99f','ffffed',.81)
material('tree_branches31',0,'b3cc89 9fbe92','fffcea',.46)
material('tree_branches29',0,'86ad6d 9bc384','f7ffde',.45)
material('TREEC',0,'83c18b 6bac97 8fb46b','c2f2c8',.66)
material('fieldgrassobj01',0,'a9d578 c8d78a','e3ffc1',.66)
material('tree_birch_trunk1',2.8,'d2d4bc','fffbed',.27)
material('europeanaspenleaves_rt_2',0,'a1c067 719c62','e2f4d4',.66)
# Additional cladding, glazing, and interior finishes from LUXE v1.0.
material('parket2',3.4,'7f5436','fff6e1',.04)
material('mp_furn_floor',3.8,'deb98c','eed0a5',.08)
material('gz_dlc_aph2_floor_wood',3.5,'624128','ffe8d2',.04)
material('woodfk',2.8,'be8965','dbb28e',.13)
material('CJ_WOOD1',1.3,'976635','bf8c58',.21)
material('granite',1.1,'353b40','ede9e5',.1)
material('GB_Ramirez_floor01',3.7,'ddd6cd','fff9ec',.01)
material('TilesPlain',1.6,'62829b','c9e4e5',.05)
material('fabric_4',.86,'c5ac92 d5bb92 989274','fff0dc',.49)
material('carpetdfs',2.7,'34353a','e7dfd8',.07)
material('bricks',3.7,'bb5b39','f4ddc9',.12)
material('wall_white',4.1,'d8cdb4','f3e7d6',.18)
material('WoodPlank',3.7,'e5d5b6','e8d4b5',.24)
material('mc_tf_panelwall2',3.54,'849591','ccd7d0',.29)
material('ws_rooftarmac1',4.3,'474844','989492',.25)
material('MetalRollup',2.4,'bfc2c3','c3cad1',.13)
material('RoofingInside',3.0,'79868e','b2bcc2',.35)
material('glassdoor',0,'7695ab','bed4df',.14)
material('door_main',0,'724439','ded3ba',.21)
material('okno_2',0,'97b2ba','cad9e8',.27)
material('trees_wall_02',0,'b9dbdf','f4f8e4',.02)
material('kitchen',0,'e9e2d7','eee6da',.16)
material('ws_stationfloor',3.8,'e0e0db','fffbf2',.15)
# Alternate tints of the same reflected sky for curtain walls.
material('okno_1',0,'224965 427188 314957','97c4db',.66)
class Tint(tuple):
    pass

def rgb(c,k=1):
    key=c.lstrip('#').lower() if isinstance(c,str) else getattr(c,'key','')
    source=bytes.fromhex(key) if isinstance(c,str) else c
    ret=Tint(min(255,round(v*k)) for v in source)
    ret.key=key
    return ret

def uv_material(tri,tint):
    info=TABLE.get(getattr(tint,'key',''))
    if not info:return '',tuple(tint),[(0.,0.)]*3
    name,period,base,gain=info
    colors=tuple(round(b*(1-gain)+gain*v) for v,b in zip(tint,base))
    p,q,r=tri
    u,v=[[t[i]-p[i] for i in range(3)] for t in (q,r)]
    n=[u[i-2]*v[i-1]-u[i-1]*v[i-2] for i in range(3)]
    axis=max(range(3),key=lambda i:abs(n[i]))
    a,b=[(1,2),(0,2),(0,1)][axis]
    if name in ('sw_grass01','grass_tile','Grass_128HV','asf2'):
        # Continuous, slightly warped UV field, shared across sector edges.
        from math import sin,cos
        def sample(x,y,z):
            return ((.8*x+.6*y+.76*sin(y*.128)+.45*cos(x*.133))/period,
                    (.6*x-.8*y+.81*sin(x*.12)-.29*cos(y*.163))/period)
        return name,colors,[sample(*p) for p in tri]
    if period:
        return name,colors,[(p[a]/period,-p[b]/period) for p in tri]
    if axis==2:return '',tuple(tint),[(0.,0.)]*3
    x,y=[min(t[j] for t in tri) for j in (a,b)]
    w,h=[max(t[j] for t in tri)-lo for j,lo in [(a,x),(b,y)]]
    if min(w,h)<.25:return '',tuple(tint),[(0.,0.)]*3
    return name,colors,[((p[a]-x)/w,1-(p[b]-y)/h) for p in tri]
