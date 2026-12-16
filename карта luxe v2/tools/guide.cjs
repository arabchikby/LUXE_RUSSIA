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
  const l=d.layout,all=[...l.halls,...l.rooms]
  const shots=[...l.halls.map((h,i)=>[i?'-hall'+i:'-lobby',i?h.name+' · '+i:'Вход',h]),
     ...l.rooms.map(r=>['-'+r.no,r.no+' · '+r.name,r]),['-plan','Вид сверху'],['','Фасад']]
  const xx=all.map(t=>t.grid[0]),yy=all.map(t=>t.grid[1])
  const x0=Math.min(...xx),y1=Math.max(...yy)
  const cols=Math.max(...xx)-x0+1,rows=y1+1
  const openings=new Map()
  const add=(a,b)=>openings.set(a,(openings.get(a)||[]).concat(b))
  for(const a of l.halls)for(const b of all){
   const dx=b.grid[0]-a.grid[0],dy=b.grid[1]-a.grid[1]
   if(Math.abs(dx)+Math.abs(dy)!==1 || b.no&&(dx!==b.normal[0]||dy!==b.normal[1]))continue
   add(a,dx>0?'east':dx<0?'west':dy>0?'north':'south')
   if(b.no)add(b,dx>0?'west':dx<0?'east':dy>0?'south':'north')
  }
  for(const [k,[suffix,title,r]] of shots.entries()){
   const data=await sharp(dir+'views/'+d.kind+suffix+(/-(plan|10[1-6]|hall[1-9])$/.test(suffix)?'.webp':'.png')).resize(1440).webp({quality:91}).toBuffer()
   images+='<figure'+(k?' hidden':'')+'><button class="zoom" aria-label="Увеличить вид"><img loading="lazy" alt="'+title+'" src="data:image/webp;base64,'+data.toString('base64')+'"></button><figcaption>'+title+'</figcaption></figure>'
   const compact={'Индивидуальное обслуживание':'Премиум','Кабинет консультаций':'Приём','Кабинет начальника':'Начальник','Кабинет директора':'Директор','Корпоративный отдел':'Отдел','Служба поддержки':'Поддержка','Комната персонала':'Персонал','Приём заявлений':'Заявления','Зал совещаний':'Совещания','Диспетчерская':'Диспетчер','Самообслуживание':'Терминалы','Пост медсестры':'Медпост','Инвентарная':'Инвентарь','Операционный зал':'Обслуживание','Дежурная часть':'Дежурная'}
   let css='',text=title,door='',path=''
   if(r){
    const [gx,gy]=r.grid
    css='left:'+(gx-x0)*100/cols+'%;top:'+(y1-gy)*100/rows+'%;width:'+100/cols+'%;height:'+100/rows+'%;'
    text='<b>'+(r.no|| (k?'Холл '+k:'↑'))+'</b>'+(compact[r.name]||r.name)
    if(r.zones)text+='<small>'+r.zones.map(z=>'▣').join(' ')+'</small>'
    door=(openings.get(r)||[]).map(side=>'<i class="'+side+'"></i>').join('')
    path=r.route.map(c=>l.halls.findIndex(h=>String(h.center)===String(c))).filter(v=>v>=0).join(',')
   }
   tabs+='<button class="room '+(!r?(suffix?'outside plan':'outside'):r.no?'cabinet':'public')+'" data-path="'+path+'" aria-label="'+title+'" style="'+css+'" aria-pressed="'+(!k)+'">'+text+door+'</button>'
  }
  images+='<div class="title">'+l.title+'</div><div class="rooms" style="--cols:'+cols+';--rows:'+rows+'">'+tabs+'</div><p>Выберите комнату. Подсветка покажет путь от входа, светлые разрывы — проходы. Нажмите на вид, чтобы увеличить.</p>'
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
.title{font-weight:600;color:#c3d5e7}
.rooms{position:relative;margin:12px 0 56px;height:calc(var(--rows)*clamp(78px,5.5vw,106px));background:#091429;border:1px solid #23354e}
.room{position:absolute;line-height:1.12;color:#edf3fa;border:2px solid #536780;background:#1f3653;font-size:clamp(11px,.83vw,14px);padding:3px;overflow-wrap:anywhere}
.room b,.room small{display:block;color:#bcd2e8;font-size:11px;letter-spacing:0;margin:3px 0}
.room.public{background:#283343;color:#c9d7e7}
.room.onpath{background:#205650;color:#c2f9e9}
.room[aria-pressed=true],.room:hover{background:#166553;color:white;outline:2px solid #8de8c7;outline-offset:-4px;z-index:1}
.room i{position:absolute;background:#dfefdc;z-index:2}
.east,.west{width:5px;height:23%;top:38.5%}.west{left:-3px}.east{right:-3px}
.north,.south{height:5px;width:23%;left:38.5%}.north{top:-3px}.south{bottom:-3px}
.outside{top:calc(100% + 9px);width:49%;height:35px;right:0;border-radius:6px}.outside.plan{left:0}
@media(min-width:1041px){main{grid-template-columns:180px minmax(0,1.27fr) minmax(380px,1fr)}}
@media(max-width:480px){article{padding:9px}.room{padding:1px;font-size:10px}}
figure[hidden]{display:none}
.zoom{width:100%;padding:0;display:block;cursor:zoom-in;background:none}
.zoom img{max-height:47vh;object-fit:contain}.zoom:after{content:'⤢';position:absolute;right:8px;top:8px;padding:1px 9px;background:#091021de;border-radius:6px;font-size:22px}
figcaption{pointer-events:none}
dialog{border:1px solid #354861;padding:10px;width:min(1480px,96vw);color:white;border-radius:14px;background:#0d192a}
dialog::backdrop{background:#02070fe8}
dialog img{width:100%;height:auto;max-height:77vh;object-fit:contain;display:block}
dialog footer{display:flex;align-items:center;gap:10px;padding:10px 2px 0}
dialog strong{flex:1;font-size:clamp(12px,1.2vw,17px)}
dialog button{border-radius:8px;background:#243a54;padding:6px 14px;min-height:40px}
dialog button:hover{background:#315773}
@media(max-width:600px){dialog footer{flex-wrap:wrap;gap:5px}dialog strong{flex-basis:100%}}
</style>
<header><h1>Организации города и островов</h1><b>LUXE RUSSIA &nbsp; / &nbsp; V2</b></header>
<main><nav>${links}</nav><section><div class="map">${plan}${pins}</div>
<p>Выберите номер на карте или название в списке. Войдите в метку пешком. Для возврата отойдите от неё на 2,1 м или дальше и снова войдите. Запасные команды — <code>/enter</code> и <code>/exit</code>.</p>
<p>Мир 0 · Интерьер 0 · Тестовый сервер с luxe_v2. Изображения получены из моделей карты.</p></section>
<aside aria-live="polite">${cards}</aside></main>
<dialog aria-label="Просмотр организации"><img alt=""><footer><strong aria-live="polite"></strong>
<button id="prev" aria-label="Предыдущий вид">←</button><button id="next" aria-label="Следующий вид">→</button>
<button id="close">Закрыть</button></footer></dialog>
<script>
const viewer=document.querySelector('dialog')
let step
viewer.querySelector('#close').onclick=()=>viewer.close()
viewer.querySelector('#prev').onclick=()=>step(-1)
viewer.querySelector('#next').onclick=()=>step(1)
viewer.onkeydown=e=>{
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();step(e.key==='ArrowLeft'?-1:1)}
}
viewer.onclick=e=>{if(e.target===viewer)viewer.close()}
document.querySelectorAll('article').forEach(card=>{
 const buttons=card.querySelectorAll('.room')
 const pictures=card.querySelectorAll('figure')
 const showPhoto=k=>{
  buttons[k].click()
  const source=pictures[k].querySelector('img')
  const photo=viewer.querySelector('img')
  photo.src=source.src
  photo.alt=source.alt
  viewer.querySelector('strong').textContent=card.querySelector('h2').textContent+' · '+source.alt
  step=delta=>showPhoto((k+delta+pictures.length)%pictures.length)
 }
 pictures.forEach((pic,i)=>pic.querySelector('.zoom').onclick=()=>{
  showPhoto(i)
  viewer.showModal()
 })
 buttons.forEach((b,k)=>b.onclick=()=>{
  pictures.forEach((f,n)=>f.hidden=n!==k)
  const route=b.dataset.path.split(',')
  buttons.forEach((t,n)=>t.classList.toggle('onpath',route.includes(String(n))))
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
