// Produce a self-contained, offline location guide for testers and level designers.
const fs=require('fs'), sharp=require('sharp')
const dir=__dirname+'/../'
const locations=JSON.parse(fs.readFileSync(dir+'doors.json','utf8')).filter(d=>d.organization)
const plan=fs.readFileSync(dir+'plan.svg','utf8').replace(/viewBox="[^"]+" width="1572" height="1572"/,'viewBox="395 175 935 662"')
const names=['Мэрия','Полиция','ГИБДД','МЧС','Больница','Банк','Редакция новостей','Таксопарк']
const colors=['#ffdc83','#83b9ff','#83b9ff','#ff9077','#76e5cb','#76e5cb','#e9a6ff','#ffdc83']
async function create(){
 let pins='',links='',cards=''
 for(const [i,d] of locations.entries()){
  let [x,y,z]=d.door
  const left=(786+x*1572/6000-395)*100/935,top=(786-y*1572/6000-175)*100/662
  if(left<0||left>100||top<0||top>100)throw Error(d.kind)
  const button=(label,css,style)=>'<button class="'+css+'" data-id="'+i+'" style="--accent:'+colors[i]+';'+style+'" aria-label="'+names[i]+'">'+label+'</button>'
  pins+=button(i+1,'pin','left:'+left+'%;top:'+top+'%;')
  links+=button('<b>0'+(i+1)+'</b>'+names[i],'link','')
  let images=''
  for(const [suffix,label] of [['','Главный вход'],['-lobby','Приёмная']]){
   const data=await sharp(dir+'views/'+d.kind+suffix+'.png').resize(790).webp({quality:87}).toBuffer()
   images+='<figure><img alt="'+label+'" src="data:image/webp;base64,'+data.toString('base64')+'"><figcaption>'+label+'</figcaption></figure>'
  }
  cards+='<article hidden><small>ОРГАНИЗАЦИЯ 0'+(i+1)+' / 08</small><h2>'+names[i]+'</h2><code>'+[x,y,z].map(t=>t.toFixed(2)).join(', ')+'</code>'+images+'</article>'
 }
 const html=`<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Организации · LUXE v2</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1640px;padding:3vw;background:#080f20;color:#f3f6fc;font:16px/1.42 system-ui,sans-serif}
header{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:8px}h1,h2{margin:0;font-weight:650;letter-spacing:-.04em}
h1{font-size:clamp(28px,3.2vw,50px)}h2{font-size:32px;margin-bottom:6px}small,header b{color:#99b2cc;letter-spacing:.14em;font-size:12px}
main{display:grid;grid-template-columns:minmax(0,1.94fr) 1fr;gap:2vw;margin-top:1.5rem}
.map{position:relative;aspect-ratio:935/662;border:1px solid #33445f;border-radius:16px;background:#041330;overflow:hidden}
.map svg{width:100%;height:100%;display:block}button{border:none;color:white;cursor:pointer;font:inherit}
.pin{width:clamp(22px,2.45vw,36px);aspect-ratio:1;border-radius:100%;position:absolute;transform:translate(-50%,-50%);background:var(--accent);color:#091428;font-weight:800;box-shadow:0 0 0 3px #081123;font-size:clamp(12px,1.1vw,16px)}
.pin[aria-pressed=true]{box-shadow:0 0 0 3px #071226,0 0 0 6px white;z-index:2}
nav{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:14px 0}
.link{display:flex;align-items:center;text-align:left;padding:12px 10px;gap:9px;font-size:14px;border-radius:9px;background:#131e34;border:1px solid #24314b}
.link b{color:var(--accent);font-size:12px}.link:hover,.link[aria-pressed=true]{border-color:var(--accent);background:#20334d}
figure{margin:16px 0 0;position:relative}figure img{display:block;width:100%;border-radius:12px}figcaption{position:absolute;left:8px;bottom:8px;font-size:13px;background:#091021db;padding:5px 10px;border-radius:5px}
.copy{padding:4px 8px;border-radius:6px;font-size:12px;background:#253553}.copy:hover{background:#34496d}code{color:#89e7c7;font-size:15px}p{color:#afbdd0;font-size:14px}article{background:#111d31;border-radius:16px;padding:18px}
@media(max-width:940px){main{grid-template-columns:1fr}nav{grid-template-columns:repeat(2,1fr)}.link{padding:8px}h2{font-size:25px}}
</style>
<header><h1>Организации города</h1><b>LUXE RUSSIA &nbsp; / &nbsp; V2</b></header>
<main><section><div class="map">${plan}${pins}</div><nav>${links}</nav>
<p>Выберите номер на карте или название в списке. Координаты ведут к входу. Подойдите пешком и введите <code>/enter</code>. Для выхода используйте <code>/exit</code> у двери внутри.</p>
<p>Мир 0 · Интерьер 0 · Тестовый сервер с luxe_v2. Изображения получены из моделей карты.</p></section>
<aside aria-live="polite">${cards}</aside></main>
<script>
function show(i){
 document.querySelectorAll('article').forEach((a,n)=>a.hidden=n!==i)
 document.querySelectorAll('[data-id]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.id===i)))
}
document.querySelectorAll('[data-id]').forEach(b=>b.onclick=()=>show(+b.dataset.id))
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
