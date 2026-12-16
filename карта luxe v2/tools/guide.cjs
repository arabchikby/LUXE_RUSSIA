// Offline district index and print version. All pin locations come from the shipped doors.
const fs=require('fs'), sharp=require('sharp')
const dir=__dirname+'/../'
const rows=JSON.parse(fs.readFileSync(dir+'doors.json','utf8')).filter(d=>d.organization)
const plan=fs.readFileSync(dir+'plan.svg','utf8').replace(' width="1572" height="1572"','')
const groups={bank:['Банки','#69e2b6'],taxi:['Таксопарки','#ffce68'],club:['Базы группировок','#ff8e80'],service:['Городские службы','#9fc6ff']}
const names={
 city:['Мэрия','У Павловской площади'], police:['Полиция','Север города'], traffic:['ГИБДД','Южная трасса'],
 rescue:['МЧС','Запад города'], hospital:['Больница','Восточнее площади'], bank:['Сбер','Центр'],
 press:['Редакция','Восток города'], taxi:['Северный','Север города'], alfa:['Альфа-Банк','Район особняков'],
 vtb:['ВТБ','Восток города'], tbank:['Т-Банк','Южный порт'], ozon:['Озон Банк','База отдыха'],
 psb:['ПСБ','Запад города'], mts:['МТС Банк','Деревня Речная'], taxiriver:['Речное','Деревня Речная'],
 taxidock:['Порт','Южный порт'], garage:['Бокс','Северо-восток города'], pier:['Док','Южный порт'],
 clubhouse:['Клуб','База отдыха']
}
const locations=Object.keys(groups).flatMap(key=>rows.filter(d=>d.category===key))
if(locations.length!==rows.length||rows.length!==19)throw Error('Missing locations')
const number=i=>String(i+1).padStart(2,'0')
async function create(){
 let pins='',links='',cards='',markers='',legend='',last='',cy=149
 for(const [i,d] of locations.entries()){
  const [x,y,z]=d.door, [name,area]=names[d.kind], [label,color]=groups[d.category]
  const u=786+x*.262,v=786-y*.262
  if(u<0||u>1572||v<0||v>1572)throw Error(d.kind)
  const button=(txt,css,style)=>'<button class="'+css+'" data-id="'+i+'" style="--accent:'+color+';'+style+'" aria-label="'+label+' · '+name+'">'+txt+'</button>'
  pins+=button(i+1,'pin','left:'+u/15.72+'%;top:'+v/15.72+'%;')
  markers+='<circle cx="'+u+'" cy="'+v+'" r="23" fill="'+color+'" stroke="#061327" stroke-width="5"/><text x="'+u+'" y="'+(v+8)+'" font-size="24" font-weight="bold" fill="#061327" text-anchor="middle">'+(i+1)+'</text>'
  if(last!==d.category){
   links+='<h3 style="color:'+color+'">'+label+'</h3>'
   legend+='<text x="1450" y="'+cy+'" font-size="31" font-weight="bold" fill="'+color+'">'+label+'</text>'
   cy+=54
   last=d.category
  }
  legend+='<text y="'+cy+'" font-size="25"><tspan x="1450" fill="'+color+'" font-weight="bold">'+number(i)+'</tspan><tspan x="1506" fill="#ffffff">'+name+'</tspan><tspan x="1730" fill="#acc0d9">'+area+'</tspan></text>'
  cy+=48
  if(locations[i+1]?.category!==last)cy+=32
  links+=button('<b>'+number(i)+'</b>'+name,'link','')
  let images='',tabs=''
  const shots=[['-lobby', 'Приёмная'],...d.layout.rooms.map(r=>['-'+r.no,r.no+' · '+r.name]),['','Фасад']]
  for(const [k,[suffix,title]] of shots.entries()){
   const data=await sharp(dir+'views/'+d.kind+suffix+(/-10[1-5]$/.test(suffix)?'.webp':'.png')).resize(880).webp({quality:89}).toBuffer()
   images+='<figure'+(k?' hidden':'')+'><img loading="lazy" alt="'+title+'" src="data:image/webp;base64,'+data.toString('base64')+'"><figcaption>'+title+'</figcaption></figure>'
   const r=d.layout.rooms[k-1], l=d.layout
   const w=2*(l.halfHall+l.depth)
   const rect=(x,y,b,h)=>'left:'+100*x/w+'%;top:'+5*y+'%;width:'+100*b/w+'%;height:'+h*5+'%;'
   let css='',text=title,door=''
   if(k===0){
    css=rect(l.depth,10-l.rear,2*l.halfHall,10+l.rear)
    text='Приёмная<span class="entry">↑ Вход</span>'
   }else if(r){
    text='<b>'+r.no+'</b>'+r.name
    if(r.side){
     css=rect(r.side<0?0:w-l.depth,10-r.cy-r.span/2,l.depth,r.span)
     door='<i style="'+(r.side<0?'right':'left')+':-3px;top:'+(50+(r.cy-r.door)*100/r.span)+'%"></i>'
    }else{
     css=rect(l.depth,0,l.halfHall*2,10-l.rear)
     door='<i class="rear" style="left:'+(50+r.door*50/l.halfHall)+'%"></i>'
    }
   }
   tabs+='<button class="room '+(k===6?'outside':'')+'" aria-label="'+title+'" style="'+css+'" aria-pressed="'+(!k)+'">'+text+door+'</button>'
  }
  images+='<div class="rooms">'+tabs+'</div><p>Выберите помещение на плане. Светлые разрывы в стенах обозначают проходы.</p>'
  cards+='<article hidden><small style="color:'+color+'">'+label+' / '+number(i)+'</small><h2>'+name+'</h2><p>'+area+'</p><code>'+[x,y,z].map(t=>t.toFixed(2)).join(', ')+'</code> <button class="copy">Копировать</button>'+images+'</article>'
 }
 const map=await sharp(Buffer.from(plan.replace('<svg ','<svg width="1430" height="1430" '))).png().toBuffer()
 const svg='<svg xmlns="http://www.w3.org/2000/svg" width="2120" height="1430" font-family="Arial"><g transform="scale('+(1430/1572)+')">'+markers+'</g><text x="1450" y="74" fill="white" font-size="36" font-weight="bold">LUXE RUSSIA   /   19 адресов</text>'+legend+'</svg>'
 await sharp({create:{width:2120,height:1430,channels:3,background:'#08172a'}}).composite([{input:map,left:0,top:0},{input:Buffer.from(svg)}]).png().toFile(dir+'locations.png')
 const html=`<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Организации · LUXE v2</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1780px;padding:2vw;background:#070f1d;color:#f3f6fc;font:16px/1.4 system-ui,sans-serif}
header{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:8px}h1,h2,h3{margin:0;letter-spacing:-.03em}
h1{font-size:clamp(26px,3.1vw,48px)}h2{font-size:30px}h3{font-size:16px;margin:8px 0 3px}small,header b{color:#99b2cc;letter-spacing:.11em;font-size:12px}
main{display:grid;grid-template-columns:185px minmax(0,1.68fr) 1fr;gap:1.4vw;margin:1.1rem 0;align-items:start}
.map{position:relative;aspect-ratio:1;border:1px solid #33445f;border-radius:16px;background:#041330;overflow:hidden}
.map svg{width:100%;height:100%;display:block}button{color:white;cursor:pointer;font:inherit;border:none}
.pin{width:clamp(16px,2.08vw,32px);padding:0;aspect-ratio:1;border-radius:100%;position:absolute;transform:translate(-50%,-50%);background:var(--accent);color:#091428;font-weight:800;box-shadow:0 0 0 2px #081123;font-size:clamp(10px,1vw,16px)}
.pin[aria-pressed=true]{box-shadow:0 0 0 2px #071226,0 0 0 5px white;z-index:2}
nav{display:grid;gap:2px}.link{display:flex;align-items:center;text-align:left;padding:4px 8px;gap:9px;font-size:14px;border-radius:7px;background:#101b2d;border:1px solid transparent}
.link b{color:var(--accent);font-size:12px}.link:hover,.link[aria-pressed=true]{border-color:var(--accent);background:#20334d}
figure{margin:14px 0 0;position:relative}figure img{display:block;width:100%;border-radius:10px}figcaption{position:absolute;left:8px;bottom:8px;font-size:13px;background:#091021db;padding:4px 8px;border-radius:5px}
.copy{padding:4px 8px;border-radius:6px;font-size:12px;background:#253553}.copy:hover{background:#34496d}code{color:#89e7c7;font-size:14px}p{color:#afbdd0;font-size:14px;margin:5px 0 12px}article{background:#111d31;border-radius:16px;padding:16px}
@media(max-width:1040px){main{grid-template-columns:1.24fr 1fr}nav{grid-row:2;grid-column:span 2;grid-template-columns:repeat(4,1fr);gap:4px}h3{grid-column:1/-1}}
@media(max-width:720px){main{display:flex;flex-direction:column;gap:14px}section,nav,aside{width:100%}nav{order:3;grid-template-columns:repeat(2,1fr)}h2{font-size:25px}}
.rooms{position:relative;aspect-ratio:1.42;margin:16px 0 56px;background:#091429;border:2px solid #62738a}
.room{position:absolute;border:1px solid #62738a;line-height:1.15;color:#e2ebf7;background:#20324c;font-size:clamp(11px,1vw,14px);padding:3px;overflow-wrap:anywhere}
.room b{display:block;margin-bottom:4px;color:#90b0d0;font-size:11px;letter-spacing:.08em}
.room:hover,.room[aria-pressed=true]{background:#17473f;color:#adfce0;outline:1px solid #69e2b6;outline-offset:-3px}
.room i{position:absolute;width:6px;height:19%;transform:translateY(-50%);background:#d7f5e8;z-index:1}
.room .rear{bottom:-3px;transform:translateX(-50%);height:6px;width:19%}
.entry{position:absolute;left:0;bottom:10%;width:100%;font-size:12px}
.outside{top:calc(100% + 9px);width:100%;height:35px;left:0;border-radius:6px}
@media(max-width:480px){.rooms{aspect-ratio:1.08}.room{font-size:11px}}figure[hidden]{display:none}</style>
<header><h1>Организации города и островов</h1><b>LUXE RUSSIA &nbsp; / &nbsp; V2</b></header>
<main><nav>${links}</nav><section><div class="map">${plan}${pins}</div>
<p>Выберите номер на карте или название в списке. Войдите в метку пешком. Для возврата отойдите от неё на 2,1 м или дальше и снова войдите. Запасные команды — <code>/enter</code> и <code>/exit</code>.</p>
<p>Мир 0 · Интерьер 0 · Тестовый сервер с luxe_v2. Изображения получены из моделей карты.</p></section>
<aside aria-live="polite">${cards}</aside></main>
<script>
document.querySelectorAll('article').forEach(card=>{
 const buttons=card.querySelectorAll('.room')
 const pictures=card.querySelectorAll('figure')
 buttons.forEach((b,k)=>b.onclick=()=>{
  pictures.forEach((f,n)=>f.hidden=n!==k)
  buttons.forEach((t,n)=>t.setAttribute('aria-pressed',String(n===k)))
 })
})
function show(i){
 document.querySelectorAll('article').forEach((a,n)=>a.hidden=n!==i)
 document.querySelectorAll('[data-id]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.id===i)))
}
document.querySelectorAll('[data-id]').forEach(b=>b.onclick=()=>{
 show(+b.dataset.id)
 if(innerWidth<=720 && b.className==='link')document.querySelector('aside').scrollIntoView()
})
document.querySelectorAll('.copy').forEach(b=>b.onclick=async()=>{
 const code=b.previousElementSibling
 try{
  await navigator.clipboard.writeText(code.textContent)
  b.textContent='Скопировано'
 }catch{
  const r=document.createRange()
  r.selectNodeContents(code)
  getSelection().removeAllRanges()
  getSelection().addRange(r)
  b.textContent='Выделено'
 }
 setTimeout(()=>b.textContent='Копировать',1800)
})
show(0)
</script></html>`
 fs.writeFileSync(dir+'organizations.html',html)
}
create()
