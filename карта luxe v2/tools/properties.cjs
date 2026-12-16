// A self-contained tour. One plan and view per shared DFF, all 102 addresses.
const fs=require('fs'),sharp=require('sharp')
const base=__dirname+'/../'
const doors=JSON.parse(fs.readFileSync(base+'doors.json','utf8')).filter(d=>d.property)
const types={villa:'Особняки',cottage:'Деревенские дома',club:'База отдыха',showroom:'Автосалоны',warehouse:'Склады'}
async function tour(){
 let nav='',pages='',count=0
 const highlights=[]
 for(const [kind,title] of Object.entries(types)){
  const group=doors.filter(d=>d.kind===kind)
  nav+='<h2>'+title+'<small>'+group.length+'</small></h2>'
  for(const [n,model] of [...new Set(group.map(t=>t.model))].entries()){
   const addresses=group.filter(t=>t.model===model)
   const r=addresses[0].property
   const name=r.feature||(r.cars?'Выставочный зал':r.office?'Упаковка '+(r.office[0]<0?'слева':'справа'):r.passage?'Кухня со столовой':'Отдельная кухня')
   const images=[]
   for(const [file,text] of [['home','В интерьере'],['cut','Вид сверху']]){
    const src=base+'views/'+model+'-'+file+'.webp'
    const payload=await sharp(src).resize({width:1184,withoutEnlargement:true}).webp({quality:89}).toBuffer()
    images.push('<figure><img loading="lazy" alt="'+text+'" src="data:image/webp;base64,'+payload.toString('base64')+'"><figcaption>'+text+'</figcaption></figure>')
    if(file==='home'&&((kind==='villa'&&[0,1,3,5].includes(n))||(kind!=='villa'&&n===0)))highlights.push(src)
   }
   const suffix=String(n+1).padStart(2,'0')
   nav+='<button data-index="'+count+'"><b>'+suffix+'</b>'+name+'</button>'
   pages+='<article hidden><small>'+title+' / '+suffix+' · '+r.width+' × '+r.depth+' м</small><h1>'+name+'</h1><div class="views">'+images.join('')+'</div><h3>Входы с улицы</h3><p>Выберите координаты для копирования. Войдите в метку пешком.</p><div class="coords">'+addresses.map(d=>'<code>'+d.door.map(v=>v.toFixed(2)).join(', ')+'</code>').join('')+'</div><p>Модель '+model+' · '+(r.kitchen?'Кухня '+(r.kitchen<0?'слева':'справа')+' от входа':'Вход внизу плана')+'</p></article>'
   count++
  }
 }
 if(count!==32||doors.length!==102||highlights.length!==8)throw Error('Door inventory changed')
 fs.writeFileSync(base+'properties.html',`<!DOCTYPE html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Другие интерьеры · LUXE v2</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1750px;background:#0c1727;color:#f2ecdf;font:16px/1.45 Arial,sans-serif;padding:2vw}
header{display:flex;justify-content:space-between;gap:15px;align-items:center;border-bottom:1px solid #384655;padding:10px 0 20px}header strong{letter-spacing:.15em;color:#66e0bd}
main{display:grid;grid-template-columns:258px minmax(0,1fr);gap:32px;margin-top:18px}
nav{max-height:83vh;overflow:auto;padding-right:6px;scrollbar-color:#384655 #0c1727}
button{cursor:pointer;display:block;width:100%;background:none;color:#c4d0dd;border:none;text-align:left;font:inherit;font-size:14px;padding:9px 7px;border-radius:7px}
button b{margin-right:10px;color:#7ce4c9}button:hover,button[aria-current=true]{background:#1b4350;color:white}
h2{font-size:16px;margin:17px 5px 5px}h2:first-child{margin-top:0}h2 small{float:right}h1{font-size:clamp(24px,3vw,43px);margin:4px 0 16px;letter-spacing:-.04em}
small,p,figcaption{color:#a6b9ca}p{font-size:14px;margin:4px 0 12px}h3{margin-bottom:0}
.views{display:grid;grid-template-columns:1.7fr 1fr;gap:12px}figure{margin:0}img{display:block;width:100%;border-radius:9px;cursor:zoom-in}figcaption{margin-top:7px;font-size:14px}
.coords{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px}code{user-select:all;cursor:text;padding:7px 10px;background:#1a2d43;color:#84e4c4;border-radius:5px}
dialog{padding:0;border:0;background:#0c1727;border-radius:10px;max-height:95vh}dialog img{width:auto;max-height:93vh;max-width:94vw;cursor:zoom-out}dialog::backdrop{background:#03070dfa}
@media(max-width:790px){main{display:flex;flex-direction:column-reverse;gap:12px}nav{max-height:none}.views{grid-template-columns:1fr}header{flex-wrap:wrap}figure:last-child img{max-height:35vh;object-fit:contain}body{padding:14px}}
</style>
<header><strong>LUXE RUSSIA / V2</strong><span>32 модели · 102 адреса</span></header>
<main><nav>${nav}</nav><section>${pages}</section></main><dialog aria-label="Просмотр"><img alt=""></dialog>
<script>
const cards=[...document.querySelectorAll('article')],tabs=[...document.querySelectorAll('button')]
tabs.forEach((b,k)=>b.onclick=()=>{
 cards.forEach((c,n)=>c.hidden=k!==n)
 tabs.forEach((t,n)=>t.setAttribute('aria-current',String(k===n)))
 if(innerWidth<791)scrollTo(0,0)
})
const dialog=document.querySelector('dialog')
document.querySelectorAll('figure img').forEach(i=>{
 i.tabIndex=0
 i.onclick=()=>{dialog.firstChild.src=i.src;dialog.firstChild.alt=i.alt;dialog.showModal()}
 i.onkeydown=e=>{if(e.key==='Enter')i.click()}
})
dialog.onclick=()=>dialog.close()
tabs[0].click()
</script></html>`)
 const layers=await Promise.all(highlights.map(async(src,i)=>({input:await sharp(src).resize(704,396).toBuffer(),left:i%2*712,top:Math.floor(i/2)*404})))
 await sharp({create:{width:1416,height:1608,channels:3,background:'#0c1727'}}).composite(layers).jpeg({quality:94}).toFile(base+'properties.jpg')
}
tour()
