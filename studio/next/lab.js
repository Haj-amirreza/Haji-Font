const nextCache=new Map()
function nextBlob(file){
  if(!nextCache.has(file)){
    const bytes=Uint8Array.from(atob(nextPayload[file]),c=>c.charCodeAt(0))
    nextCache.set(file,URL.createObjectURL(new Blob([bytes],{type:'font/woff2'})))
  }
  return nextCache.get(file)
}
async function startLab(){
  setupTri()
  const refs=families.slice(),atlas=[],pro=[]
  for(const f of nextCatalog){
    f.next=true
    for(const k of Object.keys(f.files))f.files[k]=f.files[k].replace('.ttf','.woff2')
    if(f.photo!==undefined)atlas.push(f)
    else {f.id='Next'+f.id;pro.push(f);$('lf').add(new Option(f.label,f.id))}
    families.push(f)
    $('face').add(new Option((f.photo!==undefined?'اطلس '+f.id.slice(-2)+' · ':'')+f.label,f.id))
  }
  const texts={
    fa:'پیام شما با موفقیت ثبت شد.\nپیگیری سفارش ۰۷۸ · پنج‌شنبه، ساعت ۱۸:۳۰',
    ar:'اللُّغَةُ العَرَبِيَّةُ\nمرحبًا بكم في الصفحة الرئيسية. رقم الطلب ٠٧٨',
    en:'The quick brown fox jumps.\nReel 078 / 0O 1lI  fi  AV  0123456789'
  }
  const notes={
    Kadr:'کادر برای رابط فارسی با فاصلهٔ بیشتر بین کلمه‌ها',
    Pocket:'اعداد هم‌عرض برای مبلغ و زمان در صفحهٔ موبایل',
    Rava:'فاصلهٔ سطر و واژه برای زیرنویس و متن بلند',
    Code:'عرض یکسان ASCII و اتصال طبیعی در توضیحات فارسی',
    SignalCode:'رنگ آزمایشیِ نویسهٔ دوم در == و != و => و && و || و //',
    Proof:'فاصلهٔ اضافه را تایپ کن تا زیرخط آزمایشی را ببینی.',
    Pixel:'صفر چهارگوش و شکست پلکانی ۷ و ۸',
    Zarb:'سیلوئت پهن برای تیتر درشت و کاور',
    Boresh:'عرض فشرده و شیب بیشتر برای تیتر ریلز',
    Moj:'کشیدگی و تغییر شیب برای تایپ متحرک'
  }
  let f,w=500,serial=0,lang='fa'
  function transfer(face,weight,text){
    if(recording)return toast('تا پایان ضبط صبر کن.')
    if(text.length>$('copy').maxLength){
      if(text.length>1600)return toast('برای ارسال، حداکثر ۱۶۰۰ نویسه را انتخاب کن.')
      chooseUse(7)
    }
    chooseFace(face.id,+weight);$('copy').value=text;update()
    $('studio').scrollIntoView()
  }
  function display(){
    const n=++serial
    const base=refs.find(r=>r.id===f.origin)
    const size=+$('ls').value
    $('labDl').href=nextBlob(f.files[w]);$('labDl').download=f.files[w]
    $('labNote').textContent=notes[f.id.slice(4)]
    $('oldName').textContent='پیشین  /  '+base.label+'   ·   '+fa(w)
    $('newName').textContent='تازه  /  '+f.label+'   ·   '+fa(w)
    for(const b of $('lw').children)mark(b,+b.dataset.w===+w)
    for(const b of $('langs').children)mark(b,b.dataset.lang===lang)
    for(const el of [$('oldLine'),$('newLine')]){
      el.textContent=$('draft').value;el.style.fontSize=size+'px';el.lang=lang
    }
    return Promise.all([font(base,w),font(f,w)]).then(([prev,next])=>{
      if(n!==serial)return
      $('oldLine').style.fontFamily=prev;$('newLine').style.fontFamily=next
      const ctx=document.createElement('canvas').getContext('2d')
      const width=name=>{ctx.font=size+'px '+name;return Math.round(Math.max(...$('draft').value.split('\n').map(l=>ctx.measureText(l).width)))}
      $('labMeasure').textContent=width(prev)+' → '+width(next)+' px'
    }).catch(()=>{$('labStatus').textContent='مرورگر نتوانست این وزن را بارگذاری کند.'})
  }
  function choose(){
    f=pro.find(r=>r.id===$('lf').value)
    const weights=Object.keys(f.files)
    w=weights.includes(String(w))?w:weights[0]
    $('lw').replaceChildren()
    for(const k of weights)button('lw',fa(k),()=>{w=k;display()}).dataset.w=k
    for(const b of $('lw').children)b.className='tri'
    display()
  }
  for(const [key,name] of Object.entries({fa:'فارسی',ar:'عربی',en:'English'})){
    const b=button('langs',name,()=>{lang=key;$('draft').value=texts[key];display()})
    b.dataset.lang=key;b.className='tri'
  }
  $('draft').value=texts.fa;$('lf').value='NextPocket';$('lf').onchange=choose
  $('ls').oninput=$('draft').oninput=display
  $('night').onchange=()=>$('comparison').classList.toggle('night',$('night').getAttribute('aria-checked')==='true')
  $('labApply').onclick=()=>transfer(f,w,$('draft').value)
  $('labSave').onclick=async()=>{
    await display()
    const c=document.createElement('canvas'),s=+$('ls').value*2,q=c.getContext('2d')
    const lines=$('draft').value.split('\n'),face=await font(f,w),night=$('comparison').classList.contains('night')
    q.font=s+'px '+face
    c.width=Math.min(8192,Math.max(800,...lines.map(l=>Math.ceil(q.measureText(l).width)+120)))
    c.height=Math.ceil((lines.length*2.15+1.6)*s)
    if(c.height>8192||lines.some(l=>{q.font=s+'px '+face;return q.measureText(l).width>c.width-110})){
      $('labStatus').textContent='برای خروجی مستقیم، سطرها را کوتاه‌تر یا اندازه را کوچک‌تر کن.';return
    }
    q.fillStyle=night?'#19191c':'#faf9f5';q.fillRect(0,0,c.width,c.height)
    q.direction=lang==='en'?'ltr':'rtl';q.textAlign='center';q.font=s+'px '+face;q.fillStyle=night?'#fff':'#18171b'
    lines.forEach((l,i)=>q.fillText(l,c.width/2,(2+i*2.15)*s))
    c.toBlob(blob=>download(blob,f.id+'-'+w+'.png'))
  }
  choose()
  const history=[]
  function review(){
    const area=$('editText'),picks=editorialHints(area.value)
    $('editBack').disabled=!history.length
    $('hints').replaceChildren()
    if(!picks.length)$('hints').textContent='با قواعد محدود فعلی موردی پیدا نشد.'
    for(const h of picks.slice(0,16)){
      const row=document.createElement('div'),b=document.createElement('button')
      row.textContent=h.reason;b.className='tri'
      const show=s=>s.replace(/ /g,'·').replace(/\u200c/g,'‌¦‌')
      b.textContent='پذیرش  «'+show(h.before)+'» ← «'+show(h.after)+'»'
      b.onclick=()=>{history.push(area.value);area.setRangeText(h.after,h.start,h.end,'end');review()}
      row.append(b);$('hints').append(row)
    }
  }
  $('editBack').onclick=()=>{$('editText').value=history.pop();review()}
  $('editText').oninput=()=>{history.length=0;review()}
  $('editSend').onclick=()=>transfer(f,w,$('editText').value)
  $('proof').onclick=()=>{$('editText').value=$('copy').value;history.length=0;review();$('tCopy').click();$('workbench').scrollIntoView()}
  $('correct').onclick=$('proof').onclick
  function highlight(){
    const res=lexDraft($('codeDraft').value)
    $('lexed').replaceChildren()
    for(const token of res.tokens){
      const span=document.createElement('span');span.className=token.type;span.textContent=token.value
      $('lexed').append(span)
    }
    $('lint').textContent=res.issues.slice(0,5).join(' · ')||'در بررسی محدود موردی دیده نشد.'
  }
  $('codeDraft').oninput=highlight;highlight();review()
  for(const [id,el] of [['NextProof','editText'],['NextCode','lexed'],['NextSignalCode','codeDraft']]){
    const face=pro.find(f=>f.id===id)
    font(face,400).then(name=>$(el).style.fontFamily=name).catch(()=>$(el).style.fontFamily='monospace')
  }
  function detail(a){
    $('atlasName').textContent=a.label+' · '+a.id.slice(-2)
    $('atlasPhoto').hidden=!a.photo
    if(a.photo)$('atlasPhoto').src='data:image/jpeg;base64,'+nextImages[a.photo]
    $('atlasCuts').replaceChildren()
    const phrase=$('atlasText').value||a.phrase
    for(const k of Object.keys(a.files)){
      const row=document.createElement('div'),b=document.createElement('button'),v=document.createElement('span')
      v.textContent=phrase
      font(a,k).then(name=>v.style.fontFamily=name)
      b.className='tri';b.textContent=fa(k)+' · استودیو'
      b.onclick=()=>{$('atlasView').close();transfer(a,k,phrase)}
      row.append(v,b);$('atlasCuts').append(row)
    }
    $('atlasNote').textContent=a.note+' · '+a.base+(a.photo?'':' · برگرفته از تیتر پوستر ارسالی')
    $('atlasView').showModal()
  }
  $('atlasClose').onclick=()=>$('atlasView').close()
  const watcher=new IntersectionObserver(entries=>{
    for(const e of entries)if(e.isIntersecting){
      const a=atlas[e.target.dataset.i]
      font(a,Object.keys(a.files).at(-1)).then(name=>e.target.querySelector('span').style.fontFamily=name)
      watcher.unobserve(e.target)
    }
  },{rootMargin:'180px'})
  $('atlasUse').add(new Option('همهٔ کاربردها',''))
  for(const kind of new Set(atlas.map(a=>a.usage)))$('atlasUse').add(new Option(kind,kind))
  atlas.forEach((a,i)=>{
    const card=button('atlasCards','',()=>detail(a));card.dataset.i=i
    card.style.background='#'+a.paper;card.style.color='#'+a.ink
    const label=document.createElement('small'),word=document.createElement('span'),end=document.createElement('small')
    label.textContent=fa(i+1)+' / '+a.label+' · '+a.usage
    word.textContent=a.phrase;end.textContent='دیدن ۴ وزن ↙'
    card.append(label,word,end);watcher.observe(card)
  })
  $('atlasUse').onchange=$('atlasText').oninput=()=>{
    for(const card of $('atlasCards').children){
      const a=atlas[card.dataset.i]
      card.hidden=!!$('atlasUse').value&&a.usage!==$('atlasUse').value
      card.querySelector('span').textContent=$('atlasText').value||a.phrase
    }
  }
  $('sameText').onclick=()=>{$('atlasText').value=$('atlasText').value?'':'پخش زنده';$('atlasText').oninput()}
}
