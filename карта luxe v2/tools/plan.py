from pathlib import Path
import math, re
import xml.etree.ElementTree as ET
from svg.path import parse_path, Move, Line, Close
from shapely import Polygon, LineString, Point, box, union_all, affinity
ROOT = Path(__file__).resolve().parents[1]
S = 6000/1572

def world(x,y):
    return (x-786)*S,(786-y)*S

def lines(path):
    points=[]
    for seg in parse_path(path):
        if isinstance(seg,Move):
            if len(points)>1:
                yield LineString(points)
            points=[]
        n = 1 if isinstance(seg,(Move,Line,Close)) else max(2,math.ceil(seg.length()/4))
        for j in range(n):
            z=seg.point((j+1)/n)
            points.append((z.real,z.imag))
    if len(points)>1:
        yield LineString(points)

land,streets,bridges,plots,trees,lawns,walks,centers,details=[],[],[],[],[],[],[],[],[]
def load(e,style,tx=0,ty=0,angle=0):
    a={**style,**e.attrib}
    match=re.match(r'translate\(([-.\d]+)[ ,]+([-.\d]+)\)(?: rotate\(([-.\d]+)\))?',e.get('transform',''))
    if match:
        x,y,r=match.groups()
        tx+=float(x)
        ty+=float(y)
        angle+=float(r or 0)
    def transform(g):
        g=affinity.translate(affinity.rotate(g,angle,(0,0)),tx,ty)
        return affinity.scale(affinity.translate(g,-786,-786),S,-S,origin=(0,0))
    kind=e.tag.split('}')[-1]
    color=a.get('fill')
    stroke=a.get('stroke')
    w=float(a.get('stroke-width',0))
    if kind=='path':
        paths=[transform(l) for l in lines(a['d'])]
        if color=='#414854':
            land.append(Polygon(paths[0],paths[1:]).buffer(0))
        elif stroke=='#454b54':
            bridges.extend(l.buffer(11,cap_style=2) for l in paths)
        elif stroke=='#dfdfe3':
            for l in paths:
                streets.append(l.buffer(w*.64,quad_segs=5))
                centers.append((l,w*1.28))
        elif stroke in ('#9da9bb','#a8b4ae','#8b98a1','#929eab','#a1a9ae'):
            walks.extend(l.buffer(3.4 if stroke=='#9da9bb' else w*.78) for l in paths)
        elif color in ('#a2b1bf','#bac6cf'):
            for l in paths:
                if len(l.coords)>=4:
                    plots.append((Polygon(l).buffer(0).envelope, 'villa' if color=='#bac6cf' else 'urban'))
        elif color in ('#465e56','#bbae8e'):
            lawns.extend((Polygon(l).buffer(0),color) for l in paths)
    if kind=='rect':
        x,y,b,h=[float(a.get(k,0)) for k in ['x','y','width','height']]
        g=transform(box(x,y,x+b,y+h))
        if color in ('#a2b1bf','#a5b3bf','#8898a5','#95a4b0','#d6cdb6','#778996') and min(b,h)>=5:
            plots.append((g,{'#a5b3bf':'cottage','#8898a5':'shed','#95a4b0':'shed','#778996':'shed','#d6cdb6':'office'}.get(color,'urban')))
        if color in ('#465e56','#485e58','#4c575b','#505a58','#547469','#577768','#596473','url(#stone)','#897e67','#626e7c','#67899f'):
            lawns.append((g,color))
        if color in ('#547469','#897e67','#67899f','#596473','#626e7c'):
            details.append((g,color))
    if kind=='circle' and color in ('#5b7966','#607c69'):
        trees.append(transform(Point(float(a['cx']),float(a['cy']))))
    if kind not in ('defs','text'):
        for c in e:
            load(c,a,tx,ty,angle)
load(ET.parse(ROOT/'plan.svg').getroot(),{})
road=union_all(streets).simplify(.08)
islands=union_all(land).buffer(0)
deck=union_all([islands,road.buffer(4),*bridges,*walks]).simplify(.12)
