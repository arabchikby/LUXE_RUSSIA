"""Independent readback using DragonFF; run without -O."""
import sys,struct,json,csv,math
from collections import Counter
from pathlib import Path
from gtaLib import col,dff
from plan import ROOT,centers,road,deck
from shapely import LineString,Point,Polygon,STRtree,box
sys.path.insert(0,str(ROOT))
from install import entries

assert __debug__
files=ROOT/'files'
base=files/'data/maps/TETRTALA'
records={row['name']:row for row in csv.DictReader((ROOT/'models.csv').open())}
world=json.loads((ROOT/'world.json').read_text())
doors=json.loads((ROOT/'doors.json').read_text())
def lines(f):
    for l in f.read_bytes().decode('latin1').splitlines():
        r=[s.strip() for s in l.split(',')]
        if r[0].isdigit():yield r
defs={int(row[0]):row[1] for f in base.rglob('*.IDE') for row in lines(f)}
from collections import defaultdict
locations=defaultdict(list)
instances=[]
for f in base.rglob('*.IPL'):
    for row in lines(f):
        assert defs[int(row[0])].lower()==row[1].lower(),row
        if row[1].startswith('lx2_'):
            x=records[row[1]]
            assert int(row[0])==int(x['id'])
            position=tuple(map(float,row[3:6]))
            locations[row[1]].append(position)
            if row[1].startswith('lx2_wood'):
                assert position[2]==3 and abs(position[0])<3000 and abs(position[1])<3000
            elif row[1].startswith('lx2_int'):assert position[2]==820 and f.name=='V2.IPL'
            else:assert position==tuple(float(x[k]) for k in 'xyz')
            assert row[6:]==['0','0','0','1','-1']
            instances.append(row[1])
assert len(instances)==world['instances'] and set(instances)==set(records)
for name,coords in locations.items():
    assert len(set(coords))==len(coords)
    assert len(coords)==1 or name.startswith(('lx2_wood','lx2_int'))
    assert tuple(float(records[name][k]) for k in 'xyz') in coords
assert sum(len(p) for n,p in locations.items() if n.startswith('lx2_wood'))==world['counts']['groves']
assert len({int(r['id']) for r in records.values()})==len(records)
assert road.geom_type=='Polygon' and road.is_valid and deck.covers(road)

def streams(key):
    data=(files/'texdb'/key).read_bytes()
    for name,start,n,_ in entries(data):
        yield name.decode(),data[start*2048:(start+n)*2048]
graphics={}
textures=set()
from itertools import chain
for filename,b in chain(streams('luxe2.img'),streams('luxe2city.img'),streams('luxe2veg.img')):
    name=filename[:-4]
    assert name not in graphics,name
    size=struct.unpack_from('<I',b,4)[0]+12
    assert size==int(records[name]['dff_bytes'])
    rw=dff.dff()
    rw.load_memory(b[:size])
    cl=rw.clumps[0]
    assert len(cl.atomic_list)==len(cl.geometry_list)==len(cl.frame_list)==1
    g=cl.geometry_list[0]
    assert len(g.uv_layers)==1 and len(g.uv_layers[0])==len(g.vertices)
    assert all(math.isfinite(v) for uv in g.uv_layers[0] for v in uv)
    assert all(0<=t.material<len(g.materials) for t in g.triangles)
    for mat in g.materials:
        if mat.textures:textures.add(mat.textures[0].name)
    assert len(g.triangles)==int(records[name]['faces'])
    assert len(g.vertices)==len(g.prelit_colors)
    assert all(0<=min(t.a,t.b,t.c) and max(t.a,t.b,t.c)<len(g.vertices) for t in g.triangles)
    graphics[name]=len(g.triangles)
print('DFF readback',len(graphics),flush=True)
collisions={}
floor=[]
walls=[]
trunks=[]
insidefloor=[]
insidewalls=[]
for filename,b in streams('luxe2col.img'):
    z=col.coll()
    z.load_memory(b)
    for m in z.models:
        name=m.model_name
        assert name not in collisions and records[name]['collision']==filename
        row=records[name]
        assert int(row['id'])==m.model_id
        assert len(m.mesh_faces)==int(row['col_faces'])
        collisions[name]=len(m.mesh_faces)
        for ox,oy,oz in locations[name]:
            v=[(x+ox,y+oy,z+oz) for x,y,z in m.mesh_verts]
            for t in m.mesh_faces:
                a,c,d=v[t.a],v[t.c],v[t.b]
                lo=min(a[2],c[2],d[2])
                hi=max(a[2],c[2],d[2])
                if name.startswith(('lx2_wood','lx2_garden')) and lo==3 and hi>6:
                    trunks.append((a[0],a[1]))
                if name.startswith('lx2_int'):
                    if lo==hi==820:
                        p=Polygon([a[:2],c[:2],d[:2]])
                        assert p.exterior.is_ccw
                        insidefloor.append(p)
                    if lo<822.35 and hi>820.18:
                        insidewalls.append(LineString([a[:2],c[:2],d[:2],a[:2]]))
                    continue
                if lo==hi==3 and name.startswith('lx2_land'):
                    poly=Polygon([a[:2],c[:2],d[:2]])
                    assert poly.exterior.is_ccw
                    floor.append(poly)
                elif lo<5.35 and hi>3.18:
                    walls.append(LineString([a[:2],c[:2],d[:2],a[:2]]))
assert set(graphics)==set(collisions)==set(records)
assert sum(len(locations[k])*v for k,v in graphics.items())==world['placed_triangles']
assert sum(len(locations[k])*v for k,v in collisions.items())==world['placed_collision']
print('COL readback',len(collisions),flush=True)
# Each trunk contributes two collision triangles per side, with three or four sides.
from shapely import contains_xy,prepare,union_all
from plan import islands,walks
import numpy as np
stats=world['counts']
assert len(trunks)==stats['spruce']*6+(stats['birch']+stats['linden'])*8
clear=islands.difference(road.buffer(4)).difference(union_all(walks).buffer(1))
prepare(clear)
samples_xy=np.asarray(trunks)
ok=contains_xy(clear,samples_xy[:,0],samples_xy[:,1])
assert ok.all(),samples_xy[~ok][:5]
print('Trunks clear of roads and paths',stats['trees'],flush=True)
ft=STRtree(floor)
wt=STRtree(walls)
def test(p,radius):
    assert len(ft.query(p,predicate='intersects')),('no floor',p)
    assert not len(wt.query(p,predicate='dwithin',distance=radius)),('blocked',p)
samples=0
both=0
for l,w in centers:
    for j in range(math.ceil(l.length/2)+1):
        test(l.interpolate(j*2),1.25)
        samples+=1
        if w>=9 and j>1 and 2*j<l.length-2:
            a,b=l.interpolate(j*2-.4),l.interpolate(j*2+.4)
            dx,dy=b.x-a.x,b.y-a.y
            q=math.hypot(dx,dy)
            if q<.1:continue
            p=l.interpolate(j*2)
            for direction in (-1,1):
                offset=min(3,w*.24)*direction
                test(Point(p.x-offset*dy/q,p.y+offset*dx/q),1.18)
                both+=1
print('Lane samples',both)
inside_ft=STRtree(insidefloor)
inside_wt=STRtree(insidewalls)
assert len(set(d['model'] for d in doors))==world['interior_models']
assert len({tuple(d['center']) for d in doors})==len(doors)
assert sum(len(p) for n,p in locations.items() if n.startswith('lx2_int'))==len(doors)
# A single drivable component must still connect all sites with clearance.
arteries=road.buffer(-2.4)
assert arteries.geom_type=='Polygon'
served=set()
suite_routes=0
cell_routes=0
patterns=set()
property_routes=Counter()
for door in doors:
    a,b=door['door'][:2],door['inside'][:2]
    test(Point(a),.55)
    if 'organization' in door:
        lot=Point(door['outside_center'][:2])
        served.add(next(i for i,p in enumerate(islands.geoms) if p.contains(lot)))
        # From the arrival marker, walk through each doorway into the room.
        x,y=door['center'][:2]
        plan=door['layout']
        items=plan['rooms']
        assert door['rooms']==len(items)+len(plan['halls'])
        assert [r['no'] for r in items]==list(range(101,101+len(items)))
        expected={'city':'court','traffic':'cells','police':'cells','garage':'isolation','pier':'isolation','clubhouse':'isolation'}
        assert len(items)==5+(door['kind'] in expected)
        if door['kind'] in expected:assert items[-1]['use']==expected[door['kind']]
        pattern=tuple(sorted(h['grid'] for h in plan['halls'])),tuple(sorted(r['grid'] for r in items))
        patterns.add(str(pattern))
        def check_route(name,points):
            path=LineString([b]+[(x+i,y+j) for i,j in points])
            hits=inside_wt.query(path,predicate='dwithin',distance=.46)
            assert not len(hits),(door['kind'],name,[insidewalls[h].bounds for h in hits[:4]])
            for i in range(1+math.ceil(path.length*8)):
                assert len(inside_ft.query(path.interpolate(i/8),predicate='intersects'))
        for h in plan['halls']:check_route(h['name'],h['route'])
        for r in items:
            check_route(r['no'],r['route'])
            dx,dy=r['door']
            u,v=r['normal']
            def local(a,z):return (dx+v*a+u*z,dy-u*a+v*z)
            for part in r.get('zones',[]):
                a,z=part['local']
                cross=part['front']-1.01
                check_route(r['no'],r['route']+[local(0,cross),local(a,cross),local(a,z)])
                cell_routes+=1
            if r['use']=='court':
                check_route('aisle',r['route']+[local(0,4.51)])
                for side in (-1,1):
                    check_route('bench',r['route']+[local(0,4.48),local(1.04*side,4.48),local(1.04*side,5.679)])
            suite_routes+=1
        for start,end,radius in [(door['approach'],door['door'],1.02),*((s,t,1.55) for s,t in door['drives'])]:
            nearest=min((l for l,w in centers),key=lambda l:l.distance(Point(start[:2])))
            axis=nearest.interpolate(nearest.project(Point(start[:2])))
            assert arteries.contains(axis),door['kind']
            path=LineString([axis.coords[0],start[:2],end[:2]])
            assert road.covers(Point(start[:2])),door
            assert not len(wt.query(path,predicate='dwithin',distance=radius)),(door['kind'],start)
            for i in range(30):test(path.interpolate(i/29,normalized=True),radius)
    assert int(records[door['exterior']]['sector'])!=8
    assert int(records[door['model']]['sector'])==8
    assert door['inside'][2]>800 and door['door'][2]<10
    assert len(inside_ft.query(Point(b),predicate='intersects'))
    assert len(inside_ft.query(Point(door['center'][:2]),predicate='intersects'))
    assert not len(inside_wt.query(LineString([b,door['center'][:2]]),predicate='dwithin',distance=.55)),door
    # Follow the hall through the four doorways with a 90 cm clear walking width.
    if 'property' in door:
        meta=door['property']
        x,y=door['center'][:2]
        def interior_path(category,points):
            line=LineString([(x+a,y+b) for a,b in points])
            hits=inside_wt.query(line,predicate='dwithin',distance=.449)
            assert not len(hits),(category,door['model'],[insidewalls[k].bounds for k in hits[:4]])
            for i in range(1+math.ceil(line.length*8)):
                assert len(inside_ft.query(line.interpolate(i/8),predicate='intersects'))
            property_routes[category]+=1
        if 'passage' in meta:
            xx=meta['passage']
            a=meta['kitchen']*2.639
            interior_path('arches',[(a,-meta['depth']*.26),(a,-1.37),(xx,-1.37),(xx,1.37),(a,1.37),(a,meta['depth']*.26)])
        if 'office' in meta:
            u,v=meta['office']
            interior_path('packing',[(0,0),(u,0),(u,v+2.563)])
        for u,v in meta.get('cars',[]):
            interior_path('display',[(0,0),(u,0),(u,v+3.43)])
            blocked=inside_wt.query(LineString([(x+u-1.4,y+v),(x+u+1.4,y+v)]),predicate='intersects')
            assert len(blocked),door['model']
    if door['rooms']==4:
        x,y=door['center'][:2]
        depth=(y-b[1]+2)*2
        for side in [-1,1]:
            for sign in [-1,1]:
                target=y+side*depth*.26
                passage=LineString([(x,y),(x,target),(x+sign*2.63,target)])
                assert not len(inside_wt.query(passage,predicate='dwithin',distance=.45)),(door,side,sign)
                assert len(inside_ft.query(Point(x+sign*2.63,target),predicate='intersects'))
assert len(set(d['organization'] for d in doors if 'organization' in d))==stats['organizations']==19
assert len(served)==5,served
org=[d for d in doors if 'organization' in d]
assert Counter(d['category'] for d in org)==dict(service=6,bank=7,taxi=3,club=3)
assert suite_routes==101 and cell_routes==9 and len(patterns)==19,(suite_routes,cell_routes,len(patterns))
print('Distinct plans',len(patterns),'Walkable compartments',cell_routes)
print('Walkable civic rooms',suite_routes)
assert property_routes['packing']==40 and property_routes['display']==4 and property_routes['arches']>8
print('Property routes',property_routes)
print('Islands served',len(served),'closest pair',min((round(math.dist(a['door'],b['door'])),a['kind'],b['kind']) for i,a in enumerate(org) for b in org[i+1:]))
print('Civic facilities with pedestrian routes and twin driveways',stats['organizations'])
print('Hallway and side room access',sum(4 for door in doors if door['rooms']==4))
catalog=json.loads((ROOT/'textures.json').read_text())
assert textures<=set(catalog),textures-set(catalog)
print('Textures',len(textures),sorted(textures))
# Compare every scripted transition and every coordinate after Pawn rounding.
import re
script=(ROOT/'server/luxe_v2.pwn').read_text(encoding='ascii')
rows=re.findall(r'^    [{]([-., 0-9]+)[}]',script,re.M)
assert len(rows)==len(doors)==world['counts']['paths']
for row,door in zip(rows,doors):
    values=[float(v) for v in row.split(',')]
    coords=[*door['door'],*door['inside'],door['angle']]
    assert len(values)==7 and all(abs(a-b)<.0001 for a,b in zip(values,coords))
    assert math.dist(door['outside_center'],door['door'])>2.5
    point=Point(door['inside'][:2])
    assert all(math.dist(door['inside'],d['inside'])>10 for d in doors if d is not door)
    assert (*door['center'][:2],820) in locations[door['model']]
    assert math.dist(point.coords[0],door['center'][:2])<25
print('All portal destinations matched')

test(Point(world['spawn'][:2]),.55)
from plan import world as xy
square=Point(xy(786,497))
test(square,120)
for row in base.glob('luxe*.IPL'):
    for entry in lines(row):
        if not entry[1].startswith('lx2_'):
            assert square.distance(Point(float(entry[3]),float(entry[4])))>120
print('Central plaza clear to 120 m')
print('Road stations',samples,'doorways',len(doors),'spawn OK')
print('Triangles',sum(graphics.values()),'collision',sum(collisions.values()))
