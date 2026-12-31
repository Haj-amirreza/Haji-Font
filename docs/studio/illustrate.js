// All artwork uses a 1000-unit-wide drawing space. No remote images or fonts.
const palettes=[
 ['#110f38','#4e32ae','#ff9072','#ffda70','#fff6da','#241754','#110f31'],
 ['#c12c22','#ff6219','#ffd160','#ffecaa','#fff5d9','#922123','#391631'],
 ['#003763','#048cbc','#9bfddc','#99f8d0','#fffde7','#04528c','#072f63'],
 ['#053b2a','#078356','#e4f27c','#f4fd89','#fffbe3','#035033','#052e28'],
 ['#650f36','#ec2355','#ff978b','#ffbaae','#fff5db','#af1548','#570934'],
 ['#73152a','#e85219','#ffa930','#ffde65','#fff6d9','#ab2d13','#531728'],
 ['#1c122d','#591765','#fa4543','#eaff55','#fff8ec','#941e50','#23102c'],
 ['#142348','#515ea4','#baf1ff','#93f8ff','#ffffff','#313873','#172650']
]
const tau=2*Math.PI
function randomGenerator(seed){
 return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
}
function brush(ctx){
 const fill=(color)=>{ctx.fillStyle=color;ctx.fill()}
 const poly=(color,...points)=>{
  ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();fill(color)
 }
 const rect=(color,x,y,w,h)=>{ctx.fillStyle=color;ctx.fillRect(x,y,w,h)}
 const circle=(color,x,y,r)=>{ctx.beginPath();ctx.arc(x,y,r,0,tau);fill(color)}
 const stamp=(x,y,angle,size,callback)=>{
  ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.scale(size,size);callback();ctx.restore()
 }
 function star(x,y,s,c,rot=0){
  stamp(x,y,rot,s,()=>{ctx.beginPath();ctx.moveTo(0,-1.25)
   for(let i=0;i<4;i++){ctx.quadraticCurveTo(.075,-.08,1.25,0);ctx.rotate(tau/4)}
   fill(c)})
 }
 function leaf(x,y,s,c,rot){
  stamp(x,y,rot,s,()=>{ctx.beginPath();ctx.moveTo(0,-1);ctx.quadraticCurveTo(1,0,0,1);ctx.quadraticCurveTo(-1.1,-.14,0,-1);fill(c);poly('#10112526',[0,-1],[0,1],[.13,.18])})
 }
 function heart(x,y,s,c,a){
  stamp(x,y,a,s,()=>{ctx.beginPath();ctx.moveTo(0,1);ctx.bezierCurveTo(-2,-.3,-.55,-1.48,0,-.5);ctx.bezierCurveTo(.55,-1.48,2,-.3,0,1);fill(c)})
 }
 return {fill,poly,rect,circle,star,stamp,leaf,heart}
}
function scene(ctx,h,k,seed){
 const {fill,poly,rect,circle,star,stamp,leaf,heart}=brush(ctx)
 const r=randomGenerator(450+seed),[top,mid,base,hot,ink,far,near]=palettes[k]
 const grad=ctx.createLinearGradient(0,0,0,h*.85)
 grad.addColorStop(0,top);grad.addColorStop(.56,mid);grad.addColorStop(1,base)
 rect(grad,0,0,1000,h)
 function glow(x,y,R,c){
  const g=ctx.createRadialGradient(x,y,0,x,y,R);g.addColorStop(0,c);g.addColorStop(1,c.slice(0,7)+'00')
  rect(g,x-R,y-R,R*2,R*2)
 }
 glow(640,h*.59,490,base+'55')
 for(let i=0;i<140;i++){
  const x=r()*1000,y=r()*h*.8
  ctx.globalAlpha=.24+r()*.55;circle(ink,x,y,1+r()*2.6)
 }
 ctx.globalAlpha=1
 function ridge(y,amplitude,c,detail=15){
  const pts=[[-5,h+1]]
  for(let i=-1;i<=detail+1;i++){
   const x=i*1000/detail
   pts.push([x,y+amplitude*(.6*Math.sin(i*.7)+.35*Math.cos(i*1.4)+r()-.45)])
  }
  poly(c,...pts,[1010,h+1])
 }
 function mountains(y,c){
  for(let j=-1;j<=6;j++){
   const x=j*180+r()*90, peak=y-(.05+.08*r())*h
   poly(c,[x-315,y+110],[x-99,peak+60],[x-76,peak+65],[x,peak],[x+95,peak+62],[x+113,peak+51],[x+304,y+105],[x+304,h],[x-315,h])
   poly(ink+'4d',[x-74,peak+64],[x,peak],[x+60,peak+39],[x+18,peak+26],[x,peak+45],[x-4,peak+22])
  }
 }
 function skyline(y,c,lit){
  for(let x=-10;x<1000;){
   const w=20+r()*56,Y=y-h*(.012+r()*.092)
   rect(c,x,Y,w,h-Y)
   if(r()<.5)rect(c,x+w*.25,Y-11,w*.4,12)
   if(r()<.35)rect(c,x+w*.4,Y-27,2,28)
   for(let a=x+7;a<x+w-6;a+=11)for(let b=Y+10;b<Math.min(h,y+70);b+=16)
    if(r()<lit)rect(r()>.45?hot:base,a,b,5+r()*4,4+r()*4)
   x+=w-1
  }
 }
 function milad(x,y,s){
  stamp(x,y,0,s,()=>{
   poly(near,[-31,0],[-9,-298],[9,-298],[31,0])
   poly('#573977',[-3,0],[2,-299],[7,-299],[15,0])
   rect(near,-4,-477,8,171);rect(near,-2,-532,4,61)
   poly(near,[-62,-350],[62,-350],[21,-292],[-21,-292])
   for(let i=0;i<6;i++){
    const w=55-i*5;rect(near,-w,-355+i*11,w*2,6);rect(i%2?base:'#846bea',-w+3,-350+i*11,w*2-6,2.5)
   }
   rect(near,-37,-375,74,22);rect(near,-49,-375,98,5)
   rect(near,-17,-404,34,35)
   for(let j=0;j<6;j++)rect(hot,-30+j*11,-367,5,7)
   for(let i=0;i<4;i++)rect(base,-4,-468+i*20,8,8)
   glow(0,-532,20,'#ff744daa');circle('#ff8767',0,-532,5)
  })
 }
 function wave(y,c,f){
  ctx.beginPath();ctx.moveTo(-20,y)
  for(let i=0;i<5;i++)ctx.bezierCurveTo(i*240+40,y-f,i*240+140,y+f,i*240+220,y)
  ctx.lineTo(1200,h);ctx.lineTo(-20,h);fill(c)
 }
 if(k===0){
  const x=750,y=h*.168,R=Math.min(h*.072,108)
  glow(x,y,3.3*R,'#ffd88060')
  stamp(x,y,-.52,R,()=>{
   ctx.beginPath();ctx.arc(0,0,1,-Math.PI/2,Math.PI/2,true)
   ctx.bezierCurveTo(-.63,.37,-.63,-.37,0,-1);fill(hot)
  })
  star(x+R*.23,y-R*.05,R*.27,ink)
  for(let i=0;i<11;i++)star(30+r()*940,r()*h*.26,5+r()*11,i%2?hot:ink,r()*.5)
  for(const [a,b,l] of [[.23,.13,100],[.85,.31,71],[.44,.2,47],[.18,.66,62]])
   poly('#fff9ddaf',[a*1000,b*h],[a*1000+l,b*h-l*.58],[a*1000+4,b*h+4])
  mountains(h*.81,'#7751a7')
  ridge(h*.8,48,'#593e99')
  skyline(h*.892,far,.18)
  milad(790,h*.907,Math.min(1,h/1680))
  skyline(h*.985,near,.29)
  for(let i=0;i<12;i++){
   const x=r()*1000,y=h*(.91+r()*.1)
   rect('#0d0b29',x,y,44,h-y);rect('#0d0b29',x+10,y-10,21,12)
  }
 }else if(k===1||k===7){
  const R=Math.min(260,h*.18)
  circle(hot,500,h*.76,R)
  if(k===1)for(let i=0;i<7;i++)rect(base,177,h*.76+17*i,650,3+i)
  mountains(h*.79,k===7?'#c6e5fa':'#df4524')
  ridge(h*.827,70,far,12);ridge(h*.924,95,near,16)
  if(k===7)for(let i=0;i<90;i++)circle(ink,r()*1000,r()*h,r()*6)
  else for(let j=0;j<6;j++){
   const x=150+r()*590,y=h*(.06+r()*.17)
   poly(near,[x-27,y-11],[x,y],[x+24,y-10],[x,y+10])
  }
 }else if(k===2){
  circle('#ffe4a0',720,h*.73,Math.min(115,h*.16))
  for(let i=0;i<6;i++){
   const y=h*(.72+i*.056)
   wave(y-9,ink,100);wave(y,[mid,far,'#157fc0',mid,near,'#094885'][i],100)
  }
  for(let j=0;j<24;j++){
   ctx.beginPath();ctx.arc(r()*1000,r()*h,6+r()*22,0,tau);ctx.lineWidth=3;ctx.strokeStyle=ink+'4a';ctx.stroke()
  }
 }else if(k===3||k===5){
  ridge(h*.78,80,far);ridge(h*.9,92,near)
  for(let i=0;i<105;i++){
   const x=r()*1000,y=i<65?h*(.77+r()*.28):h*(r()*.26-.08)
   leaf(x,y,28+r()*100,[hot,base,far,mid,near][i%5],r()*3.1)
  }
 }else if(k===4){
  for(let i=0;i<50;i++){
   const x=r()*1000,y=h*r()
   if(y<h*.3||y>h*.63||x<130||x>870)heart(x,y,20+r()*95,[hot,base,far,mid,near][i%5],r()-.5)
  }
 }else{
  for(let i=0;i<48;i++){
   const a=i*tau/48
   stamp(500,h*.46,a,1,()=>{
    const y=270+r()*490
    poly(i%5===0?hot:base+'74',[0,y],[0,1800],[100,1800])
   })
  }
  for(const x of [140,833])stamp(x,x===140?h*.79:h*.19,.28,1,()=>poly(hot,[-72,31],[1,-118],[63,-118],[13,-20],[86,-27],[-55,131],[0,18]))
 }
 for(const [x,y,z] of [[.12,.27,19],[.88,.59,24],[.29,.16,16],[.09,.56,11],[.57,.105,10],[.94,.39,14]])
  star(x*1000,y*h,z,ink)
 // Fine risograph speckle baked into the background, away from the text.
 const grain=ctx.getImageData(0,0,ctx.canvas.width,ctx.canvas.height)
 for(let j=0;j<grain.data.length;j+=4){
  const noise=(r()-.5)*19
  grain.data[j]+=noise;grain.data[j+1]+=noise;grain.data[j+2]+=noise
 }
 ctx.putImageData(grain,0,0)
}

function adBackground(ctx,h){
 const {rect,circle,poly,fill,stamp}=brush(ctx), c='#09201f'
 const tall=h>950
 ctx.fillStyle='#fff';ctx.fillRect(0,0,1000,h)
 const cx=tall?500:206, cy=tall?h*.75:h*.55
 stamp(cx,cy,0,Math.min(1.33,h/570),()=>{
  for(let j=-6;j<=6;j++)rect('#121a4220',34*j,-251,1,510)
  for(let j=-7;j<=7;j++)rect('#121a4220',-199,j*34,405,1)
  for(const [a,b] of [[-178,-230],[179,-230],[-178,211],[179,211]]){
   rect('#191736aa',a-9,b,18,1);rect('#191736aa',a,b-9,1,18)
  }
  function suit(k,shirt){
   ctx.beginPath()
   ctx.moveTo(-178,340);ctx.lineTo(-130,-42);ctx.quadraticCurveTo(-127,-63,-111,-68)
   ctx.lineTo(-36,-105);ctx.lineTo(-39,-139)
   ctx.bezierCurveTo(-102,-256,91,-263,44,-143)
   ctx.lineTo(35,-107);ctx.lineTo(122,-66);ctx.lineTo(178,340);fill(k)
   if(shirt){
    poly('#a3c2fe',[-54,-100],[0,-49],[49,-100],[26,38],[-26,38])
    poly('#08173b',[0,-49],[18,-35],[7,-20],[24,124],[-23,124],[-7,-20],[-17,-35])
    poly('#3364d8',[-72,-81],[-45,-105],[0,67],[45,-105],[71,-81],[45,-46],[67,-30],[0,110],[-67,-30],[-47,-43])
    poly('#acc9ff',[49,58],[80,44],[91,65],[49,69])
   }
  }
  suit(c)
  stamp(0,105,0,.68,()=>suit('#103288',true))
  circle('#4076ff',0,-12,45)
  poly('#d6e5ff',[-20,-6],[17,-40],[6,-16],[21,-16],[-14,15],[-5,-6])
 })
}
const cacheArt=new Map()
function background(w,H,topic,seed){
 const key=[w,H,topic,seed].join()
 if(!cacheArt.has(key)){
  const c=document.createElement('canvas');c.width=w;c.height=H
  const ctx=c.getContext('2d')
  ctx.scale(w/1000,w/1000)
  scene(ctx,H*1000/w,topic,seed)
  if(cacheArt.size>=4)cacheArt.delete(cacheArt.keys().next().value)
  cacheArt.set(key,c)
 }
 return cacheArt.get(key)
}
// Fit using shaped ink bounds. Keep Persian runs intact even in the motion effect.
function typeset(ctx,s,maxWidth,maxHeight){
 const font=n=>ctx.font=n+'px '+s.face
 const measure=line=>{
  const m=ctx.measureText(line)
  return {line,width:m.actualBoundingBoxLeft+m.actualBoundingBoxRight,
   top:m.actualBoundingBoxAscent,bottom:m.actualBoundingBoxDescent,
   shift:(m.actualBoundingBoxLeft-m.actualBoundingBoxRight)/2}
 }
 const reference=s.subline?39:s.bottom?43:180
 font(reference)
 const rows=[]
 for(const block of s.text.trim().split(/\n/)){
  let row=''
  for(const w of block.trim().split(/\s+/)){
   const next=row?row+' '+w:w
   if(row&&ctx.measureText(next).width>maxWidth*(s.subline?1.02:s.bottom?1.06:s.smart?1.35:1.75)){rows.push(row);row=w}
   else row=next
  }
  if(row)rows.push(row)
 }
 if(!rows.length)return []
 let lines=rows.map(measure)
 const factor=lines.length<3&&s.smart&&!s.ad ? .12:.24
 const size=Math.min(maxWidth/Math.max(1,...lines.map(l=>l.width)),maxHeight/Math.max(1,lines.reduce((sum,l)=>sum+l.top+l.bottom,0)+(lines.length-1)*factor*reference))*reference
 const px=Math.max(3,Math.min(size*s.size/100, s.ad?maxHeight*.75:maxHeight*1.14))
 font(px)
 lines=rows.map(measure)
 const space=px*factor
 let y=-(lines.reduce((sum,l)=>sum+l.top+l.bottom,0)+(lines.length-1)*space)/2
 for(const l of lines){l.y=y+l.top;y+=l.top+l.bottom+space}
 return lines
}
function paint(canvas,s,alpha=false,t=1){
 const ctx=canvas.getContext('2d'),w=canvas.width,H=canvas.height,h=1000*H/w,k=s.topic
 const {fill,leaf,heart,star,poly,circle,rect,stamp}=brush(ctx)
 const [top,mid,base,hot,ink,far,near]=palettes[k]
 ctx.resetTransform();ctx.clearRect(0,0,w,H)
 if(!alpha&&s.smart&&!s.ad&&!s.photo)ctx.drawImage(background(w,H,k,s.seed),0,0)
 ctx.save();ctx.scale(w/1000,w/1000)
 if(!alpha){
  if(s.ad)adBackground(ctx,h)
  else if(!s.smart)rect(s.bg,0,0,1000,h)
  if(s.photo){
   const im=s.photo,scale=Math.max(1000/im.width,h/im.height)
   ctx.drawImage(im,(1000-scale*im.width)/2,(h-scale*im.height)/2,scale*im.width,scale*im.height)
   if(s.smart)rect('#16112955',0,0,1000,h)
  }
 }
 const tall=h>950
 if(s.document){paintPaper(ctx,s,h);ctx.restore();return}
 const artistic=s.smart&&!s.ad
 const cx=s.ad&&!tall?710:500
 const cy=s.ad?h*(tall ? .22:.31):h*(artistic ? .434:s.bottom ? .78:.5)
 ctx.textAlign='center';ctx.direction='rtl';ctx.textBaseline='alphabetic'
 ctx.translate(cx,cy)
 if(artistic)ctx.rotate(-.064)
 const width=s.ad&&!tall?448:artistic?809:820
 const height=s.ad?h*(tall ? .29:.4):s.bottom?h*.23:Math.min(h*(artistic ? .42:.64),820)
 const lines=typeset(ctx,s,width,height)
 for(const [i,l] of lines.entries()){
  const prog=Math.max(0,Math.min(1,(t-.27*i/lines.length)/.69)), ease=1-(1-prog)**3
  const tone=s.color||(artistic?(i===lines.length-1?hot:ink):'#12121c')
  ctx.save();ctx.globalAlpha=ease
  const y=l.y+(1-ease)*Math.min(h*.12,100)
  const x=s.ad&&!tall?230-l.width/2+l.shift:l.shift
  ctx.translate(x,y);ctx.scale(.84+ease*.16,.84+ease*.16)
  const mark=(c,x,y)=>{ctx.fillStyle=c;ctx.fillText(l.line,x,y)}
  const b=l.bottom,a=l.top,lh=b+a,side=l.width/2
  if(artistic){
   const d=Math.min(27,lh*.095)
   for(let z=d;z>0;z-=2)mark(near,-z*.42,z)
   mark(tone,0,0)
   // Intersect a theme-specific drawing with the actual letter silhouettes.
   const layer=document.createElement('canvas')
   layer.width=Math.ceil(l.width+10);layer.height=Math.ceil(lh+10)
   const m=layer.getContext('2d')
   m.font=ctx.font;m.direction='rtl';m.textAlign='center'
   m.fillText(l.line,side+l.shift+5,a+5)
   // Attach illustration details to an actual ink edge rather than a fixed letter position.
   if(i===0&&l.width>160&&lh>68&&[2,3,4,5,6,7].includes(k)){
    const px=m.getImageData(0,0,layer.width,layer.height).data
    let tip=layer.height, anchor=0
    for(let j=Math.floor(layer.width*.21);j<layer.width*.8;j+=3){
     for(let row=0;row<tip;row++)if(px[(row*layer.width+j)*4+3]>200){tip=row;anchor=j;break}
    }
    if(tip<layer.height){
     const X=anchor-side-l.shift-5,Y=tip-a-4,z=Math.min(47,lh*.185)
     if(k===3||k===5){
      leaf(X-z*.38,Y-z*.51,z*.72,hot,-.68)
      leaf(X+z*.58,Y-z*.9,z*1.1,base,.57)
     }
     if(k===4)heart(X,Y-z*.9,z,hot,.03)
     if(k===2){
      stamp(X,Y,.22,z,()=>{ctx.beginPath();ctx.moveTo(0,0);ctx.bezierCurveTo(-1.7,-.6,.01,-1.4,0,-2.3);ctx.bezierCurveTo(.08,-1.6,1.4,-.61,0,0);fill(hot)})
     }
     if(k===6)poly(hot,[X-z*.23,Y+3],[X+z*.38,Y-z*1.01],[X+z*.08,Y-z*.97],[X+z*.98,Y-z*2],[X+z*.74,Y-z*1.28],[X+z*1.12,Y-z*1.29],[X+z*.17,Y+3])
     if(k===7)star(X,Y-z,z,hot,.14)
    }
   }
   m.globalCompositeOperation='source-in'
   m.fillStyle=base+'b5'
   m.beginPath();m.moveTo(0,lh*.76)
   for(let j=0;j<=layer.width;j+=3){
    const q=j/layer.width
    let shape=k===1?Math.abs(q*8%2-1):k===6?(q*10)%1:Math.sin(15*q+i)*.42+.5
    m.lineTo(j,lh*(.7+shape*.15))
   }
   m.lineTo(layer.width,lh+10);m.lineTo(0,lh+10);m.fill()
   ctx.drawImage(layer,-side-l.shift-5,-a-5)
   if(l.width>140&&lh>80){
    const e=i%2?1:-1,off=Math.min(428,side+25),r=Math.min(lh*.18,55),Y=(b-a)*.5
    if(k===4)heart(e*off,Y,r,hot,.3*e)
    else if(k===3||k===5)leaf(e*off,Y,r,hot,.65*e)
    else if(k===2)for(let j=0;j<3;j++)circle(ink,e*(off+j*12),Y-j*22,r/(3+j))
    else if(k===6)poly(hot,[e*off,Y+r],[e*(off+40),Y-r],[e*(off+3),Y-r*.6])
    else star(e*off,Y,r*.71,ink,.09)
   }
  }else mark(tone,0,0)
  ctx.restore()
 }
 if(s.ad&&s.sub){
  ctx.globalAlpha=Math.min(1,t*3)
  const subtitle=typeset(ctx,{...s,text:s.sub,face:'Kadr700',size:98,subline:true},width,h*(tall ? .108:.228))
  ctx.fillStyle='#134bea'
  for(const l of subtitle)ctx.fillText(l.line,(tall?0:230-l.width/2)+l.shift,l.y+h*(tall ? .25:.393))
 }
 ctx.restore()
}
function paintPaper(ctx,s,h){
 const parts=s.text.split('\n'),size=s.size*.239
 let y=115
 ctx.direction='rtl';ctx.textAlign='right';ctx.textBaseline='top'
 ctx.fillStyle=s.color||'#181724'
 s.cropped=false
 for(const [i,paragraph] of parts.entries()){
  const px=i===0?size*1.58:size
  ctx.font=px+'px '+s.face
  const rows=[];let line=''
  for(const word of paragraph.trim().split(/\s+/)){
   const next=line?line+' '+word:word
   if(line&&ctx.measureText(next).width>812){rows.push(line);line=word}
   else line=next
  }
  rows.push(line)
  for(const str of rows){
   if(y+px*1.6>h-68){s.cropped=true;return}
   ctx.fillText(str,900,y,812);y+=px*1.95
  }
  if(!i){ctx.fillRect(94,y+5,810,1);y+=38}
 }
}
