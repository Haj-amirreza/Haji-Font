// UTF-16 offsets match textarea.setRangeText. Rules never modify the draft.
function editorialHints(text, lang='fa') {
  if (lang !== 'fa') return []
  const locked = [], choices=[]
  const guard = /\x60\x60\x60[\s\S]*?(?:\x60\x60\x60|(?![\s\S]))|\x60[^\x60\n]*(?:\x60|(?![\s\S]))|«[^»]*(?:»|(?![\s\S]))|‹[^›]*(?:›|(?![\s\S]))|‘[^’]*(?:’|(?![\s\S]))|“[^”]*(?:”|(?![\s\S]))|"[^"\n]*"|'[^'\n]*'|(?:https?:\/\/|www\.)\S+|\S+@\S+|^[ \t]*(?:const |let |var |import |def |function |class |return |print\(|#|\/\/|<\w|\w+\s*=).*$/gmi
  for(const m of text.matchAll(guard)) locked.push([m.index,m.index+m[0].length])
  const faContext=/[پچژگکی]|(?:^|\s)(?:من|ما|این|تو|برای|است|شما|را|یک|با|سلام|م[یي])(?=\s|(?![\s\S]))/
  function rule(regex,replace,reason,limit=0){
    for(const m of text.matchAll(regex)){
      const a=m.index+limit, before=m[0].slice(limit), b=a+before.length
      if(locked.some(([x,y])=>a<y&&b>x)||choices.some(h=>a<h.end&&b>h.start))continue
      const line=text.slice(text.lastIndexOf('\n',Math.max(0,a-1))+1,text.indexOf('\n',a)<0?text.length:text.indexOf('\n',a))
      if(!faContext.test(line) || /[{}]|=>|:=|\b(?:https?|function)\b.*[{}]/.test(line))continue
      const after=replace(before)
      if(after!==before) choices.push({start:a,end:b,before,after,reason})
    }
  }
  rule(/[يك]/gu,s=>s==='ك'?'ک':'ی','در جملهٔ فارسی، صورت فارسی حرف را بررسی کن.')
  rule(/(?<![\p{L}\u200c])ن?می +(?:روم|روی|رود|رویم|روید|روند|کنم|کنی|کند|کنیم|کنید|کنند|آید|خواهم|خوام|شود|شد|نویسم|بینم|دانم|توانم)(?!\p{L})/gu,
       s=>s.replace(/ +/,'\u200c'),'پیشوند فعلی «می» با نیم‌فاصله به فعل می‌پیوندد.')
  rule(/(?<=[\p{Script=Arabic}]) +ها(?:یی|ی)?(?!\p{L})/gu,s=>s.replace(/^ +/,'\u200c'),'پسوند جمع «ها» را با نیم‌فاصله بنویس.')
  rule(/(?<=[\u0600-\u06ff]) +[،؛؟!]/gu,s=>s.trim(),'نشانهٔ پایان یا مکث به واژهٔ پیش از خود می‌چسبد.')
  rule(/[،؛؟!](?=[\p{L}])/gu,s=>s+' ','پس از نشانه معمولاً یک فاصله لازم است.')
  rule(/(?<=[\u0600-\u06ff]) {2,}(?=\S)/gu,()=> ' ','بین دو واژه یک فاصله کافی است.')
  rule(/(?<!\p{L})(?:کتابه|دسته|رنگه|دوسته|کاره) (?=(?:من|تو|ما|شما)(?!\p{L}))/gu,s=>s.slice(0,-2)+'ِ ','هکسرهٔ احتمالی است. فقط اگر منظورت ترکیب اضافی است، بپذیر.')
  return choices.sort((a,b)=>a.start-b.start)
}

// Deliberately small lexer for JS-like examples. No eval, parser or network.
function lexDraft(src){
  const tokens=[],issues=[], stack=[]
  const tok=(type,start,i)=>tokens.push({type,start,value:src.slice(start,i)})
  const open='([{', close=')]}'
  let i=0
  while(i<src.length){
    const j=i, c=src[i++], n=src[i]
    if(c==='/' && (n==='/'||n==='*')){
      const end=src.indexOf(n==='/'?'\n':'*/',i+1)
      if(end<0 && n==='*')issues.push('توضیح چندخطی بسته نشده است.')
      i=end<0?src.length:end+(n==='*'?2:0);tok('comment',j,i)
    }else if(['"', "'",String.fromCharCode(96)].includes(c)){
      let ok=false
      while(i<src.length){const x=src[i++];if(x==='\\'){i=Math.min(src.length,i+1);continue}
        if(x===c){ok=true;break} if(x==='\n'&&c.charCodeAt(0)!==96)break}
      if(!ok) issues.push('رشتهٔ متنی بسته نشده است.')
      tok('str',j,i)
    }else if(/[\p{L}_$]/u.test(c)){
      while(i<src.length&&/[\p{L}\d_$\u200c]/u.test(src[i]))i++
      tok(/^(const|if|else|function|let|var|true|false|for|while|return|class|new|null|await|async|throw)$/.test(src.slice(j,i))?'key':'word',j,i)
    }else if(/\d/.test(c)){
      while(i<src.length&&/[\d.]/.test(src[i]))i++
      tok('num',j,i)
    }else{
      if(open.includes(c))stack.push(c)
      if(close.includes(c)&&stack.pop()!==open[close.indexOf(c)])issues.push('بست ناهماهنگ در موقعیت '+(j+1))
      if('=!><&|'.includes(c))while(i<src.length&&'=><&|'.includes(src[i])&&i-j<3)i++
      tok(/\s/.test(c)?'space':'op',j,i)
    }
  }
  if(stack.length) issues.push('پرانتز، کروشه یا آکولاد باز مانده است.')
  const list=tokens.filter(t=>!['comment','space'].includes(t.type))
  for(let j=0;j<list.length-3;j++){
    if(list[j].value==='if' && list[j+1].value==='(' && list[j+2].type==='word' && list[j+3].value==='='){
      list[j+3].type='suspect';issues.push('انتساب در شرط دیده شد. اگر منظورت مقایسه است، === را بررسی کن.')
    }
  }
  return {tokens,issues}
}
if(typeof module!=='undefined')module.exports={editorialHints,lexDraft}
