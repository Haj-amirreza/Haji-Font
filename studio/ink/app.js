(()=>{
 const el=id=>document.getElementById('ink-'+id)
 const canvas=el('canvas'), ctx=canvas.getContext('2d')
 const match=Doodle.compile(inkPatterns)
 const {width:W,height:H}=canvas
 const stack=[]
 let state={strokes:[],hidden:false,sample:false},active=null,choices=[],chosen=0,frame=0,edit=-1,original
 const last=()=>state.strokes.at(-1)||[]
 function save(){stack.push(structuredClone(state));if(stack.length>40)stack.shift()}
 function paint(c,points,color){
   if(!points.length)return
   c.strokeStyle=c.fillStyle=color;c.lineWidth=+el('weight').value
   c.lineJoin=c.lineCap='round'
   c.beginPath()
   if(points.length===1){c.arc(...points[0],c.lineWidth/2,0,Math.PI*2);c.fill();return}
   c.moveTo(...points[0])
   for(let i=1;i<points.length;i++)c.lineTo(...points[i])
   c.stroke()
 }
 window.addEventListener('desk-theme',redraw)
 function redraw(){
   const theme = getComputedStyle(canvas)
   const ink = theme.getPropertyValue('--desk-text').trim() || '#111114'
   const accent = theme.getPropertyValue('--desk-accent').trim() || '#7434df'
   ctx.clearRect(0,0,W,H)
   for(const p of state.strokes)paint(ctx,p,ink)
   if(choices[chosen])paint(ctx,choices[chosen].extra,accent)
   if(el('edit').getAttribute('aria-checked')==='true'){
     for(const i of anchors()){
       ctx.beginPath();ctx.arc(...last()[i],12,0,Math.PI*2);ctx.fillStyle=theme.getPropertyValue('--desk-surface').trim() || '#fff';ctx.fill()
       ctx.lineWidth=4;ctx.strokeStyle=ink;ctx.stroke()
     }
   }
 }
 function anchors(){
   const p=last(),n=p.length
   if(!n)return []
   return Array.from(new Set(Array.from({length:Math.min(n,11)},(_,i)=>Math.round(i*(n-1)/Math.max(1,Math.min(n,11)-1)))))
 }
 function refresh(){
   cancelAnimationFrame(frame);frame=0
   const s=Doodle.lengths(last()).at(-1)
   choices=state.hidden||s<60?[]:match(last()).filter(o=>o.extra.every(([x,y])=>x>=0&&x<=W&&y>=0&&y<=H))
   chosen=0
   el('picks').replaceChildren()
   if(choices.length>1)choices.forEach((v,i)=>{
     const b=document.createElement('button');b.className='tri';b.textContent=v.name
     b.setAttribute('aria-pressed',!i)
     b.onclick=()=>{chosen=i;for(const btn of el('picks').children)btn.setAttribute('aria-pressed',btn===b);redraw()}
     el('picks').append(b)
   })
   el('info').textContent=!last().length?'یک مسیر پیوسته بکش':state.hidden?'خط شما ثبت شد':choices.length>1?'چند تطبیق نزدیک، یکی را انتخاب کن':choices.length?'پیشنهاد برای «'+choices[0].name+'»':'ادامهٔ مطمئنی پیدا نشد'
   el('count').textContent=last().length+' PTS'
   el('accept').disabled=el('reject').disabled=!choices.length||active!==null
   el('undo').disabled=!stack.length||active!==null
   el('save').disabled=el('clear').disabled=!last().length||active!==null
   el('progress').disabled=!state.sample||active!==null
   el('progress').parentElement.setAttribute('aria-disabled',el('progress').disabled)
   el('load').disabled=el('edit').disabled=active!==null
   redraw()
 }
 const pos=e=>Doodle.point(e.clientX,e.clientY,canvas.getBoundingClientRect(),W,H).map((v,i)=>Math.min(i?H:W,Math.max(0,v)))
 function move(e){
   if(active!==e.pointerId)return
   const path=last()
   if(edit>=0){
     const q=pos(e),center=original[edit],radius=Math.max(1,original.length/9)
     original.forEach(([x,y],i)=>{
       const t=Math.max(0,1-Math.abs(edit-i)/radius)**2
       path[i]=[Math.min(W,Math.max(0,x+t*(q[0]-center[0]))),Math.min(H,Math.max(0,y+t*(q[1]-center[1])))]
     })
   }else{
     const list=e.getCoalescedEvents?.()
     for(const event of list?.length?list:[e]){
       const p=pos(event),q=path.at(-1)
       if(Math.hypot(p[0]-q[0],p[1]-q[1])>=2&&path.length<4096)path.push(p)
     }
   }
   if(!frame)frame=requestAnimationFrame(refresh)
 }
 canvas.onpointerdown=e=>{
   if(active!==null||e.button!==0||!e.isPrimary)return
   const p=pos(e)
   edit=-1
   if(el('edit').getAttribute('aria-checked')==='true'&&last().length){
     let best=Math.max(30,23*W/canvas.clientWidth)
     for(const i of anchors()){
       const v=last()[i],d=Math.hypot(p[0]-v[0],p[1]-v[1])
       if(d<best){best=d;edit=i}
     }
     if(edit<0){el('info').textContent='یکی از دایره‌های سفید را بکش';return}
     original=last().slice()
   }
   save();active=e.pointerId;canvas.setPointerCapture(active)
   if(edit<0)state.strokes.push([p])
   state.sample=state.hidden=false
   refresh()
 }
 canvas.onpointermove=move
 canvas.onpointerup=e=>{
   if(e.pointerId!==active)return
   move(e);active=null;refresh()
 }
 canvas.onpointercancel=canvas.onlostpointercapture=e=>{
   if(e.pointerId===active){active=null;state=stack.pop();refresh()}
 }
 el('accept').onclick=()=>{
   if(!choices[chosen])return
   save();last().push(...choices[chosen].extra.slice(1));state.hidden=true;state.sample=false;refresh()
 }
 el('reject').onclick=()=>{save();state.hidden=true;refresh()}
 el('undo').onclick=()=>{
   if(!stack.length)return
   state=stack.pop()
   if(state.sample){el('progress').value=state.amount;el('example').value=state.index;el('progress').parentElement.querySelector('output').textContent=state.amount+'%'}
   refresh()
 }
 el('clear').onclick=()=>{save();state={strokes:[],hidden:false,sample:false};el('edit').setAttribute('aria-checked','false');refresh()}
 inkPatterns.forEach((v,i)=>el('example').add(new Option(v.name,i)))
 function example(){
   const index=+el('example').value,amount=+el('progress').value
   const p=inkPatterns[index].points
   const xs=p.map(a=>a[0]),ys=p.map(a=>a[1])
   const [x,y]=[Math.min(...xs),Math.min(...ys)],w=Math.max(...xs)-x,h=Math.max(...ys)-y
   const k=Math.min(W*.71/w,H*.74/h)
   const fit=p.map(([a,b])=>[W/2+(a-x-w/2)*k,H/2+(b-y-h/2)*k])
   state={strokes:[Doodle.split(fit,amount/100)[0]],sample:true,index,amount,hidden:false}
   refresh()
 }
 el('progress').oninput=()=>{if(state.sample){
   el('example').value=state.index; example()
 }}
 el('load').onclick=()=>{save();example()}
 el('edit').onchange=redraw
 el('grid').onchange=()=>canvas.parentElement.classList.toggle('dots',el('grid').getAttribute('aria-checked')==='true')
 el('weight').oninput=redraw
 for(const [key,unit] of [['duration','ms'],['split','px']])el(key).oninput=()=>el('app').style.setProperty('--'+key,el(key).value+unit)
 function busy(button,flag){button.disabled=flag;button.setAttribute('aria-busy',flag)}
 el('busy').onclick=()=>{
   const b=el('busy');busy(b,true);b.textContent='در حال بارگذاری…'
   setTimeout(()=>{busy(b,false);b.textContent='آزمون بارگذاری'},900)
 }
 el('beep').onclick=async()=>{
   const audio=new AudioContext(),osc=audio.createOscillator(),gain=audio.createGain()
   await audio.resume();osc.frequency.value=550
   gain.gain.value=(+el('gain').value)/500;gain.gain.setTargetAtTime(0,audio.currentTime+.02,.024)
   osc.connect(gain);gain.connect(audio.destination);osc.onended=()=>audio.close();osc.start();osc.stop(audio.currentTime+.16)
 }
 el('save').onclick=()=>{
   const tmp=document.createElement('canvas');tmp.width=W;tmp.height=H
   const c=tmp.getContext('2d');c.fillStyle='#fff';c.fillRect(0,0,W,H)
   for(const p of state.strokes)paint(c,p,'#111114')
   busy(el('save'),true)
   tmp.toBlob(blob=>{
     busy(el('save'),false)
     if(!blob)return
     const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='Haji-Doodle.png';a.click()
     setTimeout(()=>URL.revokeObjectURL(a.href),3000)
   })
 }
 setupTri(el('app').parentNode)
 el('grid').onchange();example()
})()
