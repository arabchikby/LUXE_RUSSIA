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
instances=[]
for f in base.rglob('*.IPL'):
    for row in lines(f):
        assert defs[int(row[0])].lower()==row[1].lower(),row
        if row[1].startswith('lx2_'):
            x=records[row[1]]
            assert int(row[0])==int(x['id']) and list(map(float,row[3:6]))==[float(x[k]) for k in 'xyz']
            assert row[6:]==['0','0','0','1','-1']
            instances.append(row[1])
assert len(instances)==len(records)==len(set(instances))
assert len({int(r['id']) for r in records.values()})==len(records)
assert road.geom_type=='Polygon' and road.is_valid and deck.covers(road)

def streams(key):
    data=(files/'texdb'/key).read_bytes()
    for name,start,n,_ in entries(data):
        yield name.decode(),data[start*2048:(start+n)*2048]
graphics={}
for filename,b in streams('luxe2.img'):
    name=filename[:-4]
    size=struct.unpack_from('<I',b,4)[0]+12
    assert size==int(records[name]['dff_bytes'])
    rw=dff.dff()
    rw.load_memory(b[:size])
    cl=rw.clumps[0]
    assert len(cl.atomic_list)==len(cl.geometry_list)==len(cl.frame_list)==1
    g=cl.geometry_list[0]
    assert len(g.triangles)==int(records[name]['faces'])
    assert len(g.vertices)==len(g.prelit_colors)
    assert all(0<=min(t.a,t.b,t.c) and max(t.a,t.b,t.c)<len(g.vertices) for t in g.triangles)
    graphics[name]=len(g.triangles)
print('DFF readback',len(graphics),flush=True)
collisions={}
floor=[]
walls=[]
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
        ox,oy,oz=[float(row[k]) for k in 'xyz']
        v=[(x+ox,y+oy,z+oz) for x,y,z in m.mesh_verts]
        for t in m.mesh_faces:
            a,c,d=v[t.a],v[t.c],v[t.b]
            lo=min(a[2],c[2],d[2])
            hi=max(a[2],c[2],d[2])
            if lo==hi==3 and name.startswith('lx2_land'):
                poly=Polygon([a[:2],c[:2],d[:2]])
                assert poly.exterior.is_ccw
                floor.append(poly)
            elif lo<5.35 and hi>3.18:
                walls.append(LineString([a[:2],c[:2],d[:2],a[:2]]))
assert set(graphics)==set(collisions)==set(records)
print('COL readback',len(collisions),flush=True)
ft=STRtree(floor)
wt=STRtree(walls)
def test(p,radius):
    assert len(ft.query(p,predicate='intersects')),('no floor',p)
    assert not len(wt.query(p,predicate='dwithin',distance=radius)),('blocked',p)
samples=0
for l,w in centers:
    for j in range(math.ceil(l.length/2)+1):
        test(l.interpolate(j*2),1.25)
        samples+=1
for door in doors:
    a,b=door['door'][:2],door['inside'][:2]
    test(Point(a),.55)
    test(Point(b),.55)
    assert not len(wt.query(LineString([a,b]),predicate='dwithin',distance=.55)),door
test(Point(world['spawn'][:2]),.55)
print('Road stations',samples,'doorways',len(doors),'spawn OK')
print('Triangles',sum(graphics.values()),'collision',sum(collisions.values()))
