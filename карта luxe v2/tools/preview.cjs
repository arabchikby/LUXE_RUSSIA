const fs=require('fs'), sharp=require('sharp')
const path=__dirname+'/../',archives=['luxe2.img','luxe2city.img','luxe2veg.img'].map(n=>fs.readFileSync(path+'files/texdb/'+n))
const rows=Object.fromEntries(fs.readFileSync(path+'models.csv','utf8').trim().split('\n').slice(1).map(line=>{let [name,,,x,y,z]=line.split(',');return [name,[+x,+y,+z]]}))
const woods={}
for(const row of fs.readFileSync(path+'files/data/maps/TETRTALA/int/V2.IPL','latin1').split('\n')){
 const [,name,,x,y,z]=row.split(', ')
 if(name?.startsWith('lx2_int'))(woods[name]??=[]).push([+x,+y,+z])
}
for(let i=1;i<=7;i++){
 for(const row of fs.readFileSync(path+'files/data/maps/TETRTALA/luxe'+i+'.IPL','latin1').split('\n')){
   const [,name,,x,y,z]=row.split(', ')
   if(name?.startsWith('lx2_wood'))(woods[name]??=[]).push([+x,+y,+z])
 }
}
const sub=(a,b)=>a.map((x,i)=>x-b[i]),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],unit=a=>a.map(x=>x/Math.hypot(...a)),cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
const cache={}
const sw=process.env.SWATCHES||'swatches'
async function load(){
 for(const file of fs.readdirSync(sw)){
  if(!file.endsWith('.png'))continue
  let name=file.slice(0,-4)
  cache[name]=await sharp(sw+'/'+file).resize(256,256,{fit:'fill'}).ensureAlpha().raw().toBuffer()
 }
}
function* scene(eye,atlas){
 for(const img of archives){
 const u=i=>img.readUInt32LE(i),h=i=>img.readUInt16LE(i)
 for(let i=0;i<u(4);i++){
 let d=i*32+8,off=u(d)*2048,n=img.toString('ascii',d+8,img.indexOf(0,d+8)).slice(0,-4)
 for(const center of (woods[n]||[rows[n]])){
 if(atlas){if(n.startsWith('lx2_int'))continue}else{
 if(n.startsWith('lx2_int')&&Math.hypot(center[0]-eye[0],center[1]-eye[1])>45)continue
 if(woods[n]&&Math.hypot(center[0]-eye[0],center[1]-eye[1])>190)continue
 if(Math.abs(center[2]-eye[2])>250||Math.hypot(center[0]-eye[0],center[1]-eye[1])>640)continue
 }
 let p=off+36
 if(u(p)!==14)throw Error(n)
 p+=12+u(p+4)+12+16+24
 let nt=u(p+4),nv=u(p+8),c=p+16,uv=c+4*nv,t=uv+8*nv,v=t+8*nt+24
 let q=v+nv*12+24, nm=u(q),mats=[]
 q+=4+nm*4
 for(let mi=0;mi<nm;mi++){
  if(u(q)!==7)throw Error('material')
  const tex=q+12+12+28
  const id=u(tex)===6?img.toString('ascii',tex+40,img.indexOf(0,tex+40)):''
  if(id&&!cache[id])throw Error(id)
  mats.push(cache[id])
  q+=u(q+4)+12
 }
 let coords=j=>[img.readFloatLE(uv+j*8),img.readFloatLE(uv+j*8+4)]
 let pts=Array.from({length:nv},(_,j)=>center.map((x,k)=>x+img.readFloatLE(v+12*j+4*k)))
 for(let j=0;j<nt;j++,t+=8){
 let a=h(t+2),b=h(t),e=h(t+6)
 yield [pts[a],pts[b],pts[e],[a,b,e].map(i=>img.readUInt32LE(c+i*4)),mats[h(t+4)],[coords(a),coords(b),coords(e)]]
 }
 }
 }
 }

}
const W=+process.env.W||800,H=Math.floor(W*9/16),S=process.argv.includes('atlas')?6144:W>1000?3072:1536
function draw(name,eye,look,fov=74,room=false,cut=null){
 const H=cut?W:Math.floor(W*9/16)
 const fw=unit(sub(look,eye)),rt=unit(cross(fw,[0,0,1])),up=cross(rt,fw),lens=.5*W/Math.tan(fov*Math.PI/360)
 const z=new Float32Array(W*H),col=new Uint32Array(W*H),depth=new Float32Array(S*S).fill(-1e4)
 const atlas=cut?.atlas,faces=scene(eye,atlas),sun=[-.73,-.65,1],light=unit(sun),scale=S/(atlas?6200:room?54:200)
 function tri(a,b,c,rgb,shadow,tex){
 let w=shadow?S:W,ht=shadow?S:H
 let x=a[0],y=a[1],dx=b[0]-x,dy=b[1]-y,du=c[0]-x,dv=c[1]-y,D=dx*dv-dy*du
 if(Math.abs(D)<.00001||(!shadow&&D>0))return
 let l=Math.max(0,Math.ceil(Math.min(x,b[0],c[0]))),r=Math.min(w-1,Math.floor(Math.max(x,b[0],c[0]))),m=Math.max(0,Math.ceil(Math.min(y,b[1],c[1]))),n=Math.min(ht-1,Math.floor(Math.max(y,b[1],c[1])))
 if(l>r||m>n)return
 let buf=shadow?depth:z
 for(let j=m;j<=n;j++){
 let u=((l-x)*dv-(j-y)*du)/D,v=((j-y)*dx-(l-x)*dy)/D
 for(let i=l;i<=r;i++,u+=dv/D,v-=dy/D){
 if(u<-.0000001||v<-.0000001||u+v>1.0000001)continue
 let q=a[2]+(b[2]-a[2])*u+(c[2]-a[2])*v,k=j*w+i
 if(buf[k]<q){
 if(shadow&&tex){
   const sx=Math.floor((a[3]*(1-u-v)+b[3]*u+c[3]*v)*256)&255
   const sy=Math.floor((a[4]*(1-u-v)+b[4]*u+c[4]*v)*256)&255
   if(tex[(sy*256+sx)*4+3]<112)continue
 }
 if(!shadow){
 if(room||a[5]!==b[5]||b[5]!==c[5]||a[6]!==b[6]||b[6]!==c[6]){
   rgb=rgb&0xff000000
   for(let ch=0;ch<3;ch++){
     const i=ch+5
     rgb|=Math.round(((1-u-v)*a[i]+u*b[i]+v*c[i])/q)<<(8*ch)
   }
 }
 let color=rgb
 if(tex){
 let X=(a[3]*(1-u-v)+b[3]*u+c[3]*v)/q*256-.5,Y=(a[4]*(1-u-v)+b[4]*u+c[4]*v)/q*256-.5
 let tx=Math.floor(X),ty=Math.floor(Y),fx=X-tx,fy=Y-ty
 let o=(tx&255)*4,s=((tx+1)&255)*4,y0=(ty&255)*1024,y1=((ty+1)&255)*1024; if(tex[y0+o+3]<95)continue
 color=rgb&0xff000000
 for(let i=0;i<3;i++){
 let value=(1-fy)*((1-fx)*tex[y0+o+i]+fx*tex[y0+s+i])+fy*((1-fx)*tex[y1+o+i]+fx*tex[y1+s+i])
 color|=Math.round(value*((rgb>>>(8*i))&255)/255)<<(8*i)
 }
 }
 col[k]=color
}
buf[k]=q
}
 }
 }
 }
 function proj(p){
 if(cut){
   const inv=1/p[2]
   return [W/2+cut.scale*p[0],H/2-cut.scale*p[1],inv,...p.slice(3).map(n=>n*inv)]
 }
 return [W/2+lens*p[0]/p[2],H/2-lens*p[1]/p[2],1/p[2],p[3]/p[2],p[4]/p[2],p[5]/p[2],p[6]/p[2],p[7]/p[2]]}
 const sh=p=>[(p[0]-eye[0]-sun[0]*p[2])*scale+S/2,(p[1]-eye[1]-sun[1]*p[2])*scale+S/2,p[2]]
 for(let [a,b,c,color,tex,uv] of faces){
 if(cut){
   if(Math.min(a[2],b[2],c[2])>822.17)continue
   const low=v=>[v[0],v[1],Math.min(821.76,v[2])]
   a=low(a);b=low(b);c=low(c)
 }
 if(!room&&Math.max(a[2],b[2],c[2])>3.2&&(atlas||Math.hypot(a[0]-eye[0],a[1]-eye[1])<175)){
   tri([...sh(a),...uv[0]],[...sh(b),...uv[1]],[...sh(c),...uv[2]],0,true,tex)
 }
 let poly=[a,b,c].map((t,index)=>{let p=sub(t,eye);return [dot(p,rt),dot(p,up),dot(p,fw),...uv[index],color[index]&255,(color[index]>>8)&255,(color[index]>>16)&255]})
 if(poly.every(p=>p[2]<.08))continue
 if(poly.some(p=>p[2]<.08)){
 let next=[]
 for(let j=0;j<3;j++){
 let p=poly[j],q=poly[(j+1)%3]
 if(p[2]>=.08)next.push(p)
 if((p[2]>=.08)!=(q[2]>=.08))next.push(p.map((x,i)=>x+(q[i]-x)*(.08-p[2])/(q[2]-p[2])))
 }
 poly=next
 }
 let normal=unit(cross(sub(b,a),sub(c,a))),shade=room?1.12:.84+.38*Math.max(0,dot(normal,light))
 let rgb=Math.floor(shade*180)<<24
 for(let p=0;p<=16;p+=8)rgb|=Math.round(color.reduce((val,t)=>val+((t>>p)&255),0)/3)<<p
 let pts=poly.map(proj)
 for(let i=2;i<pts.length;i++)tri(pts[0],pts[i-1],pts[i],rgb,false,tex)
 }
 let out=Buffer.alloc(W*H*3)
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){
 let k=W*j+i,dx=(i-W/2)/lens,dy=(H/2-j)/lens,
 rx=fw[0]+dx*rt[0]+dy*up[0],ry=fw[1]+dx*rt[1]+dy*up[1],rz=fw[2]+dy*up[2],dist=1/z[k]
 let R,G,B
 if(atlas&&!z[k]){out[3*k]=23;out[3*k+1]=64;out[3*k+2]=88;continue}
 if(cut&&dist>490){out[3*k]=13;out[3*k+1]=24;out[3*k+2]=39;continue}
 if(dist>490){
 let p=Math.pow(Math.min(1,Math.max(0,rz*1.75)),.68)
 R=201-135*p;G=221-81*p;B=235-30*p
 if(rz<0&&-eye[2]/rz<490){R=52;G=112;B=143;dist=-eye[2]/rz}else dist=0
 }else{
 let color=col[k],shading=(color>>>24)/180
 let height=eye[2]+dist*rz,sx=(rx*dist-sun[0]*height)*scale+S/2,sy=(ry*dist-sun[1]*height)*scale+S/2
 if(atlas){height=400-dist;sx=(dx*lens/cut.scale-sun[0]*height)*scale+S/2;sy=(dy*lens/cut.scale-sun[1]*height)*scale+S/2}
 let occlusion=0
 if(sx>1&&sx<S-2&&sy>1&&sy<S-2&&!room){
 for(let y=-1;y<=1;y++)for(let x=-1;x<=1;x++)if(depth[(Math.floor(sy)+y)*S+Math.floor(sx)+x]>height+.16)occlusion+=1/9
 }
 R=(color&255)*shading*(1-.38*occlusion);G=((color>>8)&255)*shading*(1-.31*occlusion);B=((color>>16)&255)*shading*(1-.19*occlusion)
 }
 let fog=cut?0:Math.min(1,(dist/490)**1.6)
 for(let [p,val] of [[0,R],[1,G],[2,B]])out[3*k+p]=Math.min(255,Math.round(val*(1-fog)+[201,221,235][p]*fog))
 }
 if(cut)return cut.paint(out,H,W)
 const view=sharp(out,{raw:{width:W,height:H,channels:3}}).resize(Math.min(1600,W))
 return /-(10[1-6]|hall[1-9]|home)$/.test(name) ? view.webp({quality:93}).toFile(path+'views/'+name+'.webp')
                             : view.png().toFile(path+'views/'+name+'.png')
}
const [x,y]=JSON.parse(fs.readFileSync(path+'doors.json')).find(d=>d.kind==='villa').center
const coords=kind=>JSON.parse(fs.readFileSync(path+'doors.json')).find(d=>d.kind===kind).center
const [a,b]=coords('cottage'),[g,h]=coords('warehouse'),[p,q]=coords('showroom')
const civic=JSON.parse(fs.readFileSync(path+'doors.json')).filter(d=>d.organization)
function chamber(d,r){
 const [x,y]=d.center
 const [u,v]=r.normal
 const [dx,dy]=r.door
 const f=(a,b,h)=>[x+dx+v*a+u*b,y+dy-u*a+v*b,820+h]
 const custom=r.no===106
 return [d.kind+'-'+r.no,f(custom?0:-.83,custom ? .29 : .66,custom?1.88:1.77),
         f(custom?0:.28,5.48,custom?1.55:1.39),custom?94:83,true]
}
function hallView(d,h,i){
 const x=d.center[0]+h.center[0],y=d.center[1]+h.center[1]
 return [d.kind+'-hall'+i,[x-.54,y-3.91,821.72],[x+.26,y+1.81,821.43],96,true]
}
function overhead(d){
 const areas=[...d.layout.halls,...d.layout.rooms],delta=d.layout.step
 const xx=areas.map(r=>r.center[0]),yy=areas.map(r=>r.center[1])
 const x=(Math.min(...xx)+Math.max(...xx))/2,y=(Math.min(...yy)+Math.max(...yy))/2
 const scale=W/Math.max(4+Math.max(...xx)-Math.min(...xx)+delta,6+.91*(Math.max(...yy)-Math.min(...yy)+delta))
 const tilt=.42,cs=Math.cos(tilt),sn=Math.sin(tilt)
 const target=[d.center[0]+x,d.center[1]+y,820.8]
 const eye=[target[0],target[1]-75*sn,target[2]+75*cs]
 function paint(out,H,W){
   // Use the same walls, openings and camera basis as the exported floor.
   const pos=(a,b,h=1.76)=>[W/2+(a-x)*scale,H/2-((b-y)*cs+(h-.8)*sn)*scale]
   const seen=new Set()
   let lines='',labels=''
   for(const r of areas){
    const [u,v]=r.center
    for(const [i,j] of [[0,1],[0,-1],[-1,0],[1,0]]){
      const a=u+delta/2*i,b=v+delta/2*j
      const key=a.toFixed(1)+'/'+b.toFixed(1)
      if(seen.has(key))continue
      seen.add(key)
      const near=areas.find(t=>t.grid[0]===r.grid[0]+i&&t.grid[1]===r.grid[1]+j)
      const entry=d.layout.rooms.some(t=>Math.abs(t.door[0]-a)+Math.abs(t.door[1]-b)<.05)
      const gap=entry?1.126:near&&!near.no&&!r.no?('SLPM'.includes(r.use)||near.use==='M'?2.86:1.626):0
      for(const [lo,hi] of gap?[[-delta/2,-gap],[gap,delta/2]]:[[-delta/2,delta/2]]){
       lines+='<path d="M'+pos(a+lo*j,b-lo*i)+'L'+pos(a+hi*j,b-hi*i)+'"/>'
      }
    }
    if(r.no){
     const [px,py]=pos(r.door[0]+1.394*r.normal[0],r.door[1]+1.394*r.normal[1],.2)
     labels+='<g transform="translate('+px+','+py+')"><rect x="-47" y="-26" width="94" height="52" rx="11" fill="'+(r.no===106?'#ffd183':'#0a2534')+'"/><text y="13" fill="'+(r.no===106?'#0a2534':'white')+'">'+r.no+'</text></g>'
    }
   }
   const [px,py]=pos(0,-10.4,.15)
   const overlay='<svg xmlns="http://www.w3.org/2000/svg" width="'+W+'" height="'+H+'"><g fill="none" stroke="#eadbc6" stroke-linecap="square" stroke-width="'+scale*.221+'">'+lines+'</g><g font-family="Arial" font-weight="bold" font-size="36" text-anchor="middle">'+labels+'<path fill="#60edbe" d="M'+px+','+py+'l-54,64h108z"/></g></svg>'
   return sharp(out,{raw:{width:W,height:H,channels:3}}).composite([{input:Buffer.from(overlay)}]).webp({quality:94}).toFile(path+'views/'+d.kind+'-plan.webp')
 }
 return [d.kind+'-plan',eye,target,56,true,{scale,paint}]
}
const properties=[...new Map(JSON.parse(fs.readFileSync(path+'doors.json')).filter(t=>t.property).map(r=>[r.model,r])).values()]
function houseViews(d){
 const l=d.property,[x,y]=d.center,w=l.width,t=l.depth,s=l.kitchen||1
 const angle=.43,scale=W/(Math.max(w,t)+2.55)
 const paint=(out,H,W)=>sharp(out,{raw:{width:W,height:H,channels:3}}).resize(1408).webp({quality:93}).toFile(path+'views/'+d.model+'-cut.webp')
 const cut=[d.model+'-cut',[x,y-75*Math.sin(angle),820.8+75*Math.cos(angle)],[x,y,820.8],54,true,{scale,paint}]
 let eye=[x-s*2.274,y-t*.374,821.71],target=[x-s*(w/2-1.3),y-t*.186,821.38]
 if(d.kind==='villa'){
   eye=[x-s*(w*.314-3.41),y-4.721,821.812];target=[x-s*w*.314,y-2.178,821.119]
 }
 if(l.office){
   eye=[x+.1,y-1.21,821.735];target=[x+l.office[0],y+l.office[1]+1.67,821.64]
 }
 if(l.cars){
   eye=[x+.334,y-t*.5+1.07,821.52];target=[x+w*.232,y-t*.27,821.108]
 }
 return [cut,[d.model+'-home',eye,target,75,true]]
}
const desk=properties.find(d=>d.kind==='cottage'&&d.property.variant%3===1)
const dx=desk.center[0]-desk.property.kitchen*(desk.property.width/2-1.35)
const dy=desk.center[1]-.695
const station=civic.find(d=>d.kind==='police')
const dispatch=station.layout.rooms.find(r=>r.use==='dispatch')
function operator(a,b,z){
 const [u,v]=dispatch.normal
 return [station.center[0]+dispatch.door[0]+v*a+u*b,station.center[1]+dispatch.door[1]-u*a+v*b,820+z]
}
function furnishing(name,kind,use,eye,target,angle){
 const d=civic.find(t=>t.kind===kind), r=d.layout.rooms.find(t=>t.use===use)
 const [u,v]=r.normal
 const at=([a,b,h])=>[d.center[0]+r.door[0]+v*a+u*b,d.center[1]+r.door[1]-u*a+v*b,820+h]
 return [name,at(eye),at(target),angle,true]
}
const dinnerX=desk.center[0]+desk.property.kitchen*(desk.property.width/2-1.3)
const dinnerY=desk.center[1]-desk.property.depth*.27
const views=[
...(process.argv.includes('atlas')?[['atlas',[0,-.001,400],[0,0,0],60,false,{atlas:true,scale:W/6200,paint:(out,H,W)=>sharp(out,{raw:{width:W,height:H,channels:3}}).jpeg({quality:95,chromaSubsampling:'4:4:4'}).toFile(path+'atlas.jpg')}]]:[]),
['dinner',[dinnerX+2.06,dinnerY-1.41,821.83],[dinnerX,dinnerY,820.989],68,true],
furnishing('mayor-desk','city','mayor',[-2.52,3.16,1.64],[.06,5.45,1.04],72),
furnishing('ward-bed','hospital','ward',[-.18,2.71,1.73],[-1.77,5.21,1.04],65),
furnishing('classroom','traffic','theory',[.15,2.15,1.63],[1.52,4.73,1.07],73),
['dispatch',operator(1.96,6.37,1.84),operator(1.83,4.63,1.29),92,true],
['workstation',[dx+.56,dy-1.58,821.76],[dx,dy-.076,821.13],57,true],
...properties.flatMap(houseViews),
...civic.map(overhead),
...civic.flatMap(d=>d.layout.halls.slice(1).map((h,i)=>hallView(d,h,i+1))),
...civic.flatMap(d=>d.layout.rooms.map(r=>chamber(d,r))),
...civic.map(e=>[e.kind,e.camera,e.look,78]),
...civic.map(e=>[e.kind+'-lobby',[e.center[0],e.center[1]-9.39,821.69],[e.center[0],e.center[1]-3.07,821.51],93,true]),
['grass',[-849,-1476,4.28],[-842,-1448,5.48],68],
['verge',[314,1760,4.05],[278,1865,6.3],71],
['loft',[x+6.6,y-2,821.63],[x+10,y-11,821.52],83,true],
['suite',[x+11.7,y+3.6,821.6],[x+16,y+7.9,821.45],84,true],
['counter',[x-5.12,y+4.75,821.62],[x-13,y+7,821.55],73,true],
['flat',[a+2,b-1.49,821.6],[a+5.3,b-4.5,821.28],83,true],
['stock',[g+.35,h-9,821.7],[g+5,h+6,821.83],77,true],
['dealer',[p+1,q-9,821.7],[p+7,q+3,821.8],76,true],
['corner',[326,1650,5.1],[352,1700,11.4],75],
['border',[112,1248,4.8],[93,1263,5.4],72],
['drive',[-2060,2257,5.1],[-2061,2318,7.5],64],
['walk',[314,1594,4.7],[273,1668,7.5],66],
['green',[-2450,2094,5.5],[-2475,2190,9],74],
['promenade',[115,1221,5.2],[18,1268,6.8],75],
['kitchen',[x-3,y+4.35,821.74],[x-10,y+6.45,821.22],78,true],
['avenue',[325,1718,5.5],[280,1900,8],71],
['houses',[-846,-1478,5.5],[-842,-1448,6.1],57],
['quarter',[284,1739,10],[340,1812,13],67],
['hall',[x,y-11,821.8],[x,y+3,821.6],80,true],
['salon',[x+2.65,y-1.7,821.8],[x+10,y-8.1,821.38],82,true],
['study',[x+3.4,y+10,821.75],[x+10,y+5,821.46],82,true],
['dining',[x-3,y-2,821.8],[x-12,y-7,821.55],79,true],
['bed',[x+3,y+5.1,821.75],[x+14,y+7,821.56],80,true],
['inside',[x+15.5,y-10.9,821.72],[x+7,y-5,821.48],78,true],
['ave',[324,1840,6],[304,1690,10]],
['high',[62,1900,38],[311,1820,6]],
['village',[-996,-1446,5.1],[-967,-1433,6]],
['stadium',[1254,1080,28],[1328,1164,5],80],
['center',[-22,1185,5],[23,1370,18]],
['bridge',[2007,12,6.7],[2007,-160,1]],
['villa',[-2452,2139,6.1],[-2477,2192,7.5],51],
['manor',[-2057,2267,6.3],[-2061,2318,7.6],54],
['terrace',[-1715,2270,7],[-1744,2318,7],55],
['square',[65,1010,88],[0,1103,3],71],
['road',[7,2033,5.3],[200,2040,9]],
['town',[325,1570,5.2],[326,1800,12]],
]
;(async()=>{await load();fs.mkdirSync(path+'views',{recursive:true});for(const v of views)if(process.argv.length<3||process.argv.includes(v[0])||(process.argv.includes('--properties')&&v[0].startsWith('lx2_int'))||(process.argv.includes('--suites')&&/-(lobby|plan|10[1-6]|hall[1-9])$/.test(v[0])))await draw(...v)
 if(process.argv.length===2||process.argv.includes('--montage')){
   const layers=await Promise.all(['city','avenue','clubhouse-lobby','grass'].map(async(n,i)=>({
     input:await sharp(path+'views/'+n+'.png').resize(800,450).toBuffer(),
     left:i%2*808,top:Math.floor(i/2)*458
   })))
   async function montage(items,file,cols,w){
     const h=w*9/16
     const cards=await Promise.all(items.map(async(e,i)=>({
     input:await sharp(path+'views/'+e.kind+(/-(10[1-6]|hall[1-9])$/.test(e.kind)?'.webp':'.png')).resize(w,h).toBuffer(),
     left:i%cols*(w+8),top:Math.floor(i/cols)*(h+8)
   })))
   await sharp({create:{width:cols*(w+8)-8,height:Math.ceil(items.length/cols)*(h+8)-8,channels:3,background:'#182432'}})
     .composite(cards).jpeg({quality:94}).toFile(path+file+'.jpg')
   }
   await montage(['dinner','mayor-desk','ward-bed','classroom'].map(kind=>({kind})),'furniture',2,848)
   const picks=['city','police','traffic','garage','pier','clubhouse']
   const labels=['Мэрия','Полиция','ГИБДД','Бокс','Док','Клуб']
   const plans=[]
   for(const [i,key] of picks.entries()){
    const left=(i%3)*816+28,top=Math.floor(i/3)*894+32
    const input=await sharp(path+'views/'+key+'-plan.webp').resize(800,800).toBuffer()
    const caption=Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="800" height="64"><text x="22" y="43" font-family="Arial" font-weight="bold" font-size="34" fill="#f4ede3">'+labels[i]+'</text><text x="776" y="43" text-anchor="end" font-family="Arial" font-size="26" fill="#ffd183">106  /  '+['Зал суда','КПЗ','КПЗ','Изолятор','Изолятор','Изолятор'][i]+'</text></svg>')
    plans.push({input,left,top:top+64},{input:caption,left,top})
   }
   await sharp({create:{width:2488,height:1820,channels:3,background:'#0d1827'}}).composite(plans).jpeg({quality:94}).toFile(path+'layouts.jpg')
   await montage(['city-106','police-106','traffic-106','garage-106','pier-106','clubhouse-106'].map(kind=>({kind})),'special',2,864)
   await montage(['city-lobby','city-104','hospital-103','press-102','bank-101','alfa-102','taxi-101','rescue-101','clubhouse-102'].map(kind=>({kind})),'rooms',3,608)
   await montage(['flat','garage-101','hospital-102','clubhouse-102','city-104','alfa-102','village','taxidock','avenue'].map(kind=>({kind})),'details',3,672)
   await montage([...civic,{kind:'avenue'}],'organizations',4,560)
   await montage([...typeForInteriors(),{kind:'salon'}],'interiors',4,544)
   function typeForInteriors(){
     return ['bank','taxi','club','service'].flatMap(k=>civic.filter(d=>d.category===k).map(d=>({kind:d.kind+'-lobby'})))
   }
   const type=(k)=>civic.filter(d=>d.category===k)
   const withLobby=d=>[d,{kind:d.kind+'-lobby'}]
   await montage(type('bank').flatMap(withLobby),'banks',2,608)
   await montage([...type('taxi'),...type('club')].flatMap(withLobby),'depots-clubs',2,608)
   await montage(['avenue','village','villa','grass','bank','vtb','alfa','tbank','taxidock','pier','garage-lobby','clubhouse-lobby'].map(kind=>({kind})),'districts',3,592)
   await sharp({create:{width:1608,height:908,channels:3,background:'#17232e'}})
     .composite(layers).png().toFile(path+'preview.png')
 }
})()
