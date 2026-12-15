"""Orthographic software preview from exported RenderWare geometry (no game required)."""
from pathlib import Path
import sys,struct,json,csv
import numpy as np
from PIL import Image
from gtaLib import dff
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from install import ROOT,entries
data=(ROOT/'files/texdb/luxe2.img').read_bytes()
rows={r['name']:r for r in csv.DictReader((ROOT/'models.csv').open())}
doors=json.loads((ROOT/'doors.json').read_text())
def render(name,x,y,s,cut=100,theta=.42):
    width,height=1600,1100
    buf=np.full((height,width),-1e7)
    img=np.full((height,width,3),[47,92,115],np.uint8)
    sin,cos=np.sin(theta),np.cos(theta)
    for key,off,size,_ in entries(data):
        row=rows[key.decode()[:-4]]
        dx,dy=float(row['x'])-x,float(row['y'])-y
        if np.hypot(dx,dy)>180+s:continue
        start=off*2048
        obj=dff.dff()
        obj.load_memory(data[start:start+12+struct.unpack_from('<I',data,start+4)[0]])
        geo=obj.clumps[0].geometry_list[0]
        verts=np.array(geo.vertices)+np.array([dx,dy,3])
        a,b,z=verts.T
        h=a*sin+b*cos
        scale=width/s
        xy=np.column_stack((width/2+(a*cos-b*sin)*scale,height/2-(h*.717+(z-3)*.697)*scale,z*.717-h*.697))
        for tri in geo.triangles:
            ids=[tri.a,tri.b,tri.c]
            v=xy[ids]
            if np.max(z[ids])>cut:continue
            u0,v0,t0=v[0]
            u1,v1,t1=v[1]-v[0]
            u2,v2,t2=v[2]-v[0]
            det=u1*v2-u2*v1
            if det>=-.01:continue
            l,r=max(0,int(min(v[:,0]))),min(width,int(max(v[:,0]))+1)
            top,bot=max(0,int(min(v[:,1]))),min(height,int(max(v[:,1]))+1)
            if r<=l or bot<=top:continue
            col=geo.prelit_colors[tri.a][:3]
            for j in range(top,bot,160):
                bottom=min(bot,j+160)
                X=np.arange(l,r)-u0
                Y=np.arange(j,bottom)[:,None]-v0
                A=(X*v2-Y*u2)/det
                B=(Y*u1-X*v1)/det
                depth=t0+A*t1+B*t2
                part=buf[j:bottom,l:r]
                mask=(A>=-1e-7)&(B>=-1e-7)&(A+B<=1.0000001)&(depth>part)
                part[mask]=depth[mask]
                img[j:bottom,l:r][mask]=col
    Image.fromarray(img).resize((1120,770),Image.Resampling.LANCZOS).save(ROOT/(name+'.png'))
for kind,name,s,cut in [('villa','interior',48,6.56),('cottage','house',40,100)]:
    p=next(e for e in doors if e['kind']==kind)
    x,y,z=p['inside']
    dx,dy,_=p['door']
    render(name,x,y,s,cut,np.arctan2(x-dx,y-dy)+.4)
render('arena',1328,1164,305)
