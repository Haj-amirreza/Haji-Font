'use strict'
const $=id=>document.getElementById(id)
const paths={
 down:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',reset:'M3 4v6h6 M4 9a8.5 8.5 0 1 1 1 8',
 spark:'M10 3Q10 12 2 13Q10 14 10 22Q11 14 19 13Q11 12 10 3Z M19 2v6m-3-3h6',
 type:'M4 7V4h16v3M12 4v16m-5 0h10',shuffle:'M3 6h3c6 0 6 12 12 12h3m-3-3 3 3-3 3M3 18h3c2 0 3-1 4-3m4-6c1-2 2-3 4-3h3m-3-3 3 3-3 3',
 check:'m2 7 3 3 6-7M13 7h8M3 15h18M3 20h13',chev:'m6 9 6 6 6-6',plus:'M12 5v14M5 12h14',
 safe:'M3 7V3h4m10 0h4v4m0 10v4h-4M3 17v4h4M8 8h8v8H8z',expand:'M3 9V3h6m6 0h6v6m0 6v6h-6M3 15v6h6',
 play:'M6 3.5v17L20 12Z',ratio:'M5 2h14v20H5zM9 18h6',x:'m5 5 14 14M19 5 5 19',
 reel:'M5 3h14q2 0 2 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 2-2zM3 9h18M7 3l4 6m2-6 4 6m-7 4 5 2.5-5 2.5z',
 ui:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
 motion:'M2 7h7M2 12h4m-4 5h7m2 3V4l11 8z',captions:'M3 4h18v16H3zM6 15h4m4 0h4M6 11h12',
 image:'M3 4h18v16H3zM3 17l6-6 5 5 3-3 4 4M15 9h1',
 game:'M8 6h8c4 0 5 7 6 12 0 3-4 2-7-2H9c-3 4-7 5-7 2C3 13 4 6 8 6M6 11h5m-2.5-2.5v5M16 10h.2M18 12h.2',
 ad:'M3 4h18v16H3zM7 8h5m-5 4h5m-5 4h3m5-8h3v8h-3z'
}
function icon(name){return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[name]+'"/></svg>'}
document.querySelectorAll('[data-i]').forEach(e=>e.innerHTML=icon(e.dataset.i))
const uses=[
 ['ریلز','reel','Boresh','9:16','شب‌های\nتهران',900],
 ['رابط کاربری','ui','Kadr','1:1','سفارش شما\nثبت شد',500],
 ['موشن','motion','Moj','9:16','موج\nدریا',900],
 ['زیرنویس فیلم','captions','Rava','16:9','شاید دوباره به خانه برگردیم.',600],
 ['تیتر ویدیو','image','Zarb','16:9','تا اوج',900],
 ['تبلیغ','ad','Estedad','16:9','دیگه تو\nپاچت نره!!',900],
 ['پیکسلی','game','Pixel','16:9','مرحله ۰۷\nامتیاز ۱۲۵',700]
]
const documentExamples=[
 'راهنمای نگارش فارسی\nدر این گزارش، نتیجهٔ بررسی خوانایی متن فارسی ارائه می‌شود. رعایت فاصلهٔ میان سطرها و انتخاب اندازهٔ مناسب، مرور سند را آسان‌تر می‌کند.\n\nتاریخ تنظیم سند ۱۴۰۵/۰۲/۰۱',
 'فصل اول · شناخت نور\nنور طبیعی در ساعت‌های مختلف روز تغییر می‌کند. برای مقایسهٔ سایه‌ها، یک سوژه را صبح و عصر از زاویهٔ ثابت ثبت کنید.\n\nتمرین اول\nدو تصویر را کنار هم بگذارید و جهت نور را در هر کدام مشخص کنید.'
]
uses.push(['سند','ad','Sahel','A4',documentExamples[0],400],
 ['زیرنویس بازی','game','Kadr','16:9','مرحله ۷ از ۸  •  زمان ۰۲:۱۵',700],
 ['جزوه','ad','Samim','A4',documentExamples[1],500],
 ['وب','ui','Vazirmatn','16:9','خوش آمدید\nجست‌وجو در سایت',500],
 ['آموزش','type','Arad','16:9','درس اول\nآشنایی با تایپوگرافی',700])
function isDocument(){return project===7||project===9}
const templates=[
 ['شب‌های\nتهران','Boresh',0],['تا اوج','Zarb',1],['موج دریا','Moj',2],['بهار نو','Moj',3],['حال خوب','Boresh',4]
]
const examples=['پاییز\nطلایی','برف می‌بارد','فردای روشن','صدای باران','جنگل سبز','سرعت نور','دوستت دارم','شب‌های\nتهران']
const fa=n=>n.toLocaleString('fa-IR')
const loads=new Map()
let project=0, family=families[0],weight=900,smart=true,color='',photo=null,seed=0
let tick=0,token=0,exampleIndex=0,timer,recording=false,playback=0,sceneState
const button=(parent,name,action)=>{
 const b=document.createElement('button');b.type='button';b.textContent=name;b.onclick=action;$(parent).append(b);return b
}
const mark=(b,value)=>b.setAttribute('aria-pressed',String(value))
function toast(text,ms=3500){
 clearTimeout(timer);$('status').textContent=text;$('status').hidden=false
 timer=setTimeout(()=>$('status').hidden=true,ms)
}
function source(f,w){return 'studio/'+(f.usage==='مرجع'?'references':'fonts')+'/'+f.files[w]}
function font(f,w){
 const id=f.id+w
 if(!loads.has(id)){
  const face=new FontFace(id,'url("'+source(f,w)+'")')
  loads.set(id,face.load().then(face=>{document.fonts.add(face);return id}).catch(e=>{loads.delete(id);throw e}))
 }
 return loads.get(id)
}
function chooseFace(id,requested){
 family=families.find(f=>f.id===id)
 $('face').value=id
 const weights=Object.keys(family.files).map(Number)
 weight=weights.reduce((a,b)=>Math.abs(a-requested)<Math.abs(b-requested)?a:b)
 $('weights').replaceChildren();$('weights').classList.toggle('many',weights.length>4)
 for(const num of weights){
  const title={400:'معمولی',500:'متوسط',600:'نیمه‌بولد',700:'بولد',800:'اکسترا',900:'سیاه'}[num]
  const b=button('weights',weights.length>4?fa(num):title,()=>{chooseFace(id,num);update()})
  b.title=fa(num);mark(b,num===weight)
 }
 $('wn').textContent=weight
 $('ttf').href=source(family,weight)
}
function setSmart(value){
 smart=value;mark($('plain'),!value);mark($('smart'),value)
 $('styleBox').hidden=!value;$('assist').hidden=!value;$('paper').hidden=value
 $('correct').hidden=true
}
function clearPhoto(){
 photo=null;$('photo').value='';$('remove').hidden=true
}
function chooseUse(i){
 project=i;const [,,id,ratio,text,w]=uses[i]
 Array.from($('uses').children).forEach((b,j)=>mark(b,Number(b.dataset.index)===i))
 $('copy').value=text;$('ratio').value=ratio;$('theme').value='auto';$('size').value=100
 $('format').value='png';$('bg').value='#faf7ef';$('guides').hidden=true;mark($('safe'),false)
 $('adfield').hidden=i!==5;setSmart([0,2,4,6].includes(i))
 $('copy').maxLength=isDocument()?1600:100
 $('copy').rows=isDocument()?5:2
 $('css').hidden=![1,10].includes(i)
 $('print').hidden=!isDocument()
 $('play').disabled=isDocument()
 $('play').hidden=isDocument()
 $('format').querySelector('[value=movie]').disabled=isDocument()
 if(i===3||i===8){$('bg').value='#191925';color='#fffaf0'}else color=''
 if(i===5)$('bg').value='#ffffff'
 clearPhoto();seed=0;chooseFace(id,w);update()
}
function swatches(){
 $('swatches').replaceChildren()
 for(const [c,label] of [['','خودکار'],['#fffaf0','سفید'],['#171522','مشکی'],['#ffcf53','زرد'],['#ff665b','مرجانی'],['#6d42ee','بنفش']]){
  const b=button('swatches','',()=>{color=c;update()})
  b.title=label;b.setAttribute('aria-label',label);b.style.background=c||'linear-gradient(135deg,#ffe56c 50%,#6341dd 50%)';mark(b,color===c)
 }
}
function fit(){
 const c=$('art'),stage=$('stage')
 const pad=stage.clientHeight<450?22:40
 const ratio=Math.min((stage.clientWidth-pad)/c.width,(stage.clientHeight-pad)/c.height)
 c.parentNode.style.width=Math.max(1,c.width*ratio)+'px'
}
function state(){
 const text=$('copy').value, match=classify(text)
 const topic=$('theme').value==='auto'?(match<0?6:match):Number($('theme').value)
 const ratio=$('ratio').value
 const [width,height]={'A4':[1654,2339],'9:16':[1080,1920],'1:1':[1080,1080],'4:5':[1080,1350],'16:9':[1920,1080]}[ratio]
 return {document:isDocument()&&!smart,text,width,height,topic,match,smart,ad:project===5&&!smart,sub:$('sub').value,face:family.id+weight,
         bg:$('bg').value,seed,photo,color,size:Number($('size').value),bottom:project===3||project===8}
}
function proof(){
 const out=proofread($('copy').value),changed=out!==$('copy').value
 $('proof').lastElementChild.textContent=changed?'پیشنهاد ویرایش را ببین':'بررسی نگارش فارسی'
 $('correct').hidden=true
}
async function update(){
 if(recording)return
 sceneState=null
 cancelAnimationFrame(playback);playback=0;$('play').innerHTML=icon('play')
 const serial=++token,s=state(),canvas=$('art')
 $('count').textContent=fa(s.text.length)+' / '+fa($('copy').maxLength)
 $('prediction').textContent=s.match<0&&$('theme').value==='auto'?'پیش‌فرض · انرژی':moods[s.topic][0]
 $('percent').textContent=fa(s.size)+'٪'
 const ratio=(s.size-35)/.81
 $('size').style.background='linear-gradient(to right,var(--v) '+ratio+'%,#e2dfea '+ratio+'%)'
 $('dimensions').textContent=s.width+' × '+s.height
 Array.from($('samples').children).forEach((b,j)=>mark(b,s.smart&&s.topic===templates[j][2]&&!s.photo))
 swatches();proof()
 try{
  await Promise.all([font(family,weight),font(families.find(f=>f.id==='Kadr'),700)])
  if(serial!==token)return
  if(canvas.width!==s.width||canvas.height!==s.height){canvas.width=s.width;canvas.height=s.height}
  fit();paint(canvas,s);sceneState=s
  $('docNote').hidden=!s.document
  $('docNote').textContent=s.cropped?'متن در یک صفحه جا نمی‌شود. اندازه را کم کن یا متن را کوتاه کن.':'سطر اول عنوان است. خروجی چاپ از همین پیش‌نمایش ساخته می‌شود.'
 }catch(e){console.error(e);toast('بارگذاری فونت یا طرح ناموفق بود. اتصال را بررسی کن.')}
}
function example(i){
 const [txt,id,k]=templates[i]
 if(project===5||isDocument())chooseUse(0)
 setSmart(true);color='';clearPhoto();$('copy').value=txt;$('theme').value='auto';$('size').value=100
 chooseFace(id,900);seed=k;update()
}
function showTemplates(){
 templates.forEach(async ([text,id,k],i)=>{
  const b=button('samples','',()=>example(i))
  b.setAttribute('aria-label',text.replace('\n',' '));b.title=b.getAttribute('aria-label')
  const c=document.createElement('canvas');c.width=360;c.height=352;b.append(c)
  const face=await font(families.find(f=>f.id===id),900)
  paint(c,{topic:k,text,smart:true,seed:k,size:105,face})
 })
}
function preview(){
 if(!sceneState||recording)return
 if(playback){cancelAnimationFrame(playback);playback=0;paint($('art'),sceneState);$('play').innerHTML=icon('play');return}
 const start=performance.now()
 $('play').innerHTML=icon('x')
 function step(now){
  const progress=Math.min(1,(now-start)/1350)
  paint($('art'),sceneState,false,progress)
  if(progress<1)playback=requestAnimationFrame(step)
  else{playback=0;$('play').innerHTML=icon('play')}
 }
 playback=requestAnimationFrame(step)
}
function download(blob,file){
 if(!blob)throw Error('empty file')
 const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=file
 document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
}
async function video(s,name){
 const c=document.createElement('canvas');c.width=s.width;c.height=s.height
 if(!window.MediaRecorder||!c.captureStream)throw Error('unsupported')
 const mime=['video/webm;codecs=vp9','video/webm;codecs=vp8','video/mp4','video/webm'].find(m=>MediaRecorder.isTypeSupported(m))
 if(!mime)throw Error('unsupported')
 const stream=c.captureStream(30),chunks=[]
 try{
  const rec=new MediaRecorder(stream,{mimeType:mime,videoBitsPerSecond:8000000})
  const result=new Promise((resolve,reject)=>{
   rec.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)}
   rec.onerror=reject;rec.onstop=resolve
  })
  rec.start();const start=performance.now()
  do{
   const elapsed=performance.now()-start
   paint(c,s,false,Math.min(elapsed/1370,1,(3100-elapsed)/600))
   await new Promise(done=>setTimeout(done,33))
  }while(performance.now()-start<3000)
  rec.stop();await result
  if(!chunks.length)throw Error('empty file')
  download(new Blob(chunks,{type:mime}),name+(mime.includes('mp4')?'.mp4':'.webm'))
 }finally{stream.getTracks().forEach(track=>track.stop())}
}
async function save(){
 if(recording)return
 if(!$('copy').value.trim()){toast('اول متن را وارد کن.');return}
 await update()
 if(!sceneState||sceneState.face!==family.id+weight)return
 if(sceneState.cropped)return toast('پیش از خروجی، حجم یا اندازهٔ متن را کم کن.')
 const s=sceneState, name='Haji-'+s.face+'-'+s.width+'x'+s.height
 const format=$('format').value
 try{
  recording=true;$('save').disabled=true;$('save').lastElementChild.textContent='در حال ساخت'
  if(format==='movie')await video(s,name)
  else{
   const c=document.createElement('canvas');c.width=s.width;c.height=s.height
   paint(c,s,format==='alpha')
   download(await new Promise(done=>c.toBlob(done)),name+(format==='alpha'?'-transparent':'')+'.png')
  }
 }catch(e){console.error(e);toast('خروجی در این مرورگر ساخته نشد. PNG یا یک مرورگر دیگر را امتحان کن.')}
 finally{recording=false;$('save').disabled=false;$('save').lastElementChild.textContent='خروجی';update()}
}
function init(){
 for(const f of families){
  const tag=f.usage==='مرجع'?f.label+' · مرجع':'حاجی '+f.label+' · '+f.usage
  $('face').add(new Option(tag,f.id))
  const index=uses.findIndex(u=>u[2]===f.id)
  const b=button('library','',()=>{
   const ref=f.usage==='مرجع'
   if(!ref)chooseUse(index)
   chooseFace(f.id,ref?weight:uses[index][5])
   update();$('studio').scrollIntoView({behavior:'smooth'})
  })
  const word=document.createElement('strong'),hint=document.createElement('small')
  word.textContent=f.label;hint.textContent=f.usage+' · '+fa(Object.keys(f.files).length)+' وزن'
  b.append(word,hint)
  const w=Number(Object.keys(f.files).at(-1))
  const observer=new IntersectionObserver(entries=>{
   if(entries[0].isIntersecting){font(f,w).then(n=>word.style.fontFamily=n);observer.disconnect()}
  },{rootMargin:'100px'})
  observer.observe(b)
 }
 for(const i of [0,4,7,3,8,1,9,10,11,2,5,6]){
  const [title,key]=uses[i]
  const b=button('uses',title,()=>{chooseUse(i);b.scrollIntoView({block:'nearest',inline:'nearest'})});b.dataset.index=i;b.insertAdjacentHTML('afterbegin',icon(key))
 }
 moods.forEach(([label],i)=>$('theme').add(new Option(label,i)))
 $('face').onchange=()=>{chooseFace($('face').value,weight);update()}
 $('css').onclick=()=>{
  const name=family.id,w=weight,css=`@font-face {
  font-family: '${name}';
  src: url('./${family.files[w]}') format('truetype');
  font-weight: ${w};
  font-display: swap;
}
.haji-fa {
  font-family: '${name}', sans-serif;
  font-weight: ${w};
  line-height: 1.9;
  direction: rtl;
}
.haji-counter { font-variant-numeric: tabular-nums; }
`
  download(new Blob([css],{type:'text/css'}),name+'-'+w+'.css')
  toast('فایل CSS و فونت را در یک پوشه قرار بده.')
 }
 $('play').onclick=preview;$('save').onclick=save
 $('copy').oninput=$('sub').oninput=$('size').oninput=$('bg').oninput=update
 $('theme').onchange=$('ratio').onchange=update
 $('color').oninput=()=>{color=$('color').value;update()}
 $('proof').onclick=()=>{
  const out=proofread($('copy').value)
  if(out===$('copy').value){toast('در فهرست خطاهای رایج، موردی پیدا نشد.');return}
  $('correct').textContent='اعمال پیشنهاد • '+out;$('correct').hidden=false
 }
 $('correct').onclick=()=>{$('copy').value=proofread($('copy').value);update()}
 $('smart').onclick=$('plain').onclick=e=>{
  const smartMode=e.currentTarget.id==='smart'
  if(smartMode===smart)return
  setSmart(smartMode);color='';$('adfield').hidden=project!==5||smart;update()
 }
 $('example').onclick=()=>{
  $('copy').value=isDocument()?documentExamples[exampleIndex++%documentExamples.length]:examples[exampleIndex++%examples.length]
  $('theme').value='auto';update()
 }
 $('reset').onclick=()=>chooseUse(project)
 $('safe').onclick=()=>{$('guides').hidden=!$('guides').hidden;mark($('safe'),!$('guides').hidden)}
 $('expand').onclick=()=>{$('stage').classList.add('big');fit()}
 $('shrink').onclick=()=>{$('stage').classList.remove('big');fit()}
 document.addEventListener('keydown',e=>{if(e.key==='Escape')$('shrink').click()})
 $('photoBtn').onclick=()=>$('photo').click()
 $('photo').onchange=async()=>{
  const file=$('photo').files[0];if(!file)return
  if(!['image/png','image/jpeg','image/webp'].includes(file.type))return toast('تصویر PNG، JPEG یا WebP انتخاب کن.')
  try{photo=await createImageBitmap(file);$('remove').hidden=false;update()}
  catch{toast('تصویر باز نشد. فایل دیگری انتخاب کن.')}
 }
 $('remove').onclick=()=>{clearPhoto();update()}
 document.querySelectorAll('[data-open]').forEach(el=>el.onclick=()=>$('guide').showModal())
 $('close').onclick=()=>$('guide').close()
 $('print').onclick=()=>{if(sceneState?.cropped)return toast('متن از محدودهٔ چاپ بیرون است.');window.print()}
 $('nextUses').onclick=()=>$('uses').scrollBy({left:-Math.min($('uses').clientWidth,470),behavior:'smooth'})
 $('prevUses').onclick=()=>$('uses').scrollBy({left:450,behavior:'smooth'})
 new ResizeObserver(fit).observe($('stage'))
 showTemplates();chooseUse(0)
}
init()
