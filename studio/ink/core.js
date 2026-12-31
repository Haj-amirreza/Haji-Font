/* Doodle Finisher — independent geometric continuation, no runtime dependencies. */
const Doodle = (() => {
  const dist = (a,b) => Math.hypot(a[0]-b[0],a[1]-b[1])
  const mix = (a,b,t) => [a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]
  function point(x,y,rect,w,h) {
    if (!(rect.width>0 && rect.height>0)) throw new RangeError('Empty drawing area')
    return [(x-rect.left)*w/rect.width,(y-rect.top)*h/rect.height]
  }
  function lengths(p) {
    const s=[0]
    for(let i=1;i<p.length;i++)s.push(s[i-1]+dist(p[i-1],p[i]))
    return s
  }
  function split(p,f) {
    if(!p.length)return [[],[]]
    if(f<=0)return [[p[0]],p.slice()]
    if(f>=1)return [p.slice(),[p.at(-1)]]
    const s=lengths(p), at=f*s.at(-1)
    if(!at)return [[p[0]],[]]
    const i=s.findIndex(x=>x>=at)
    const q=mix(p[i-1],p[i],(at-s[i-1])/(s[i]-s[i-1]))
    return [p.slice(0,i).concat([q]),[q,...p.slice(i+(at===s[i]?1:0))]]
  }
  function sample(p,count=40) {
    if (p.length<2||count<2)return []
    const s=lengths(p),total=s.at(-1),res=[p[0]]
    if(!Number.isFinite(total)||total<1e-8)return []
    let i=1
    for(let j=1;j<count-1;j++){
      const target=j*total/(count-1)
      while(i<s.length-1 && s[i]<target)i++
      res.push(mix(p[i-1],p[i],(target-s[i-1])/(s[i]-s[i-1])))
    }
    res.push(p.at(-1))
    return res
  }
  // Centred least squares with one common positive scale. No stretching of axes.
  function normalize(p){
    const n=p.length
    if(!n)return null
    const c=p.reduce(([a,b],[x,y])=>[a+x/n,b+y/n],[0,0])
    const r=Math.sqrt(p.reduce((a,t)=>a+dist(t,c)**2,0)/n)
    if(!(r>1e-8))return null
    return {c,r,q:p.map(([x,y])=>[(x-c[0])/r,(y-c[1])/r])}
  }
  function fit(a,b){
    let dot=0, cross=0
    for(let i=0;i<a.q.length;i++){
      const [x,y]=a.q[i], [u,v]=b.q[i]
      dot+=x*u+y*v
      cross+=x*v-y*u
    }
    const angle=Math.max(-.35,Math.min(.35,Math.atan2(cross,dot)))
    const cs=Math.cos(angle),sn=Math.sin(angle)
    const score=Math.sqrt(Math.max(0,2-2*(dot*cs+cross*sn)/a.q.length))
    const scale=b.r/a.r
    function apply([x,y]) {
      x-=a.c[0];y-=a.c[1]
      return [b.c[0]+scale*(cs*x-sn*y), b.c[1]+scale*(sn*x+cs*y)]
    }
    return {apply,score}
  }
  function compile(bank,count=40){
    const variants=bank.map(({name,points})=>{
      const cuts=[]
      for(let j=12;j<=46;j++){
        const [head,tail]=split(points,j/50)
        const norm=normalize(sample(head,count))
        if(norm)cuts.push({norm,tail,fraction:j/50})
      }
      return {name,cuts,full:normalize(sample(points,count))}
    })
    return function match(input,{threshold=.21,margin=.047,max=3}={}){
      if(input.length<3||input.some(p=>!Number.isFinite(p[0]+p[1])))return []
      const target=normalize(sample(input,count))
      if(!target)return []
      // A straight segment alone cannot justify a prediction.
      const [x,y]=target.q[0],[u,v]=target.q.at(-1)
      if(Math.max(...target.q.map(([a,b])=>Math.abs((a-x)*(v-y)-(b-y)*(u-x))))<.11*dist([x,y],[u,v]))return []
      const candidates=[]
      for(const {name,cuts,full} of variants){
        if(!full)continue
        let best
        for(const cut of cuts){
          const f=fit(cut.norm,target)
          if(!best||f.score<best.score)best={...f,...cut}
        }
        if(!best||best.score>threshold||fit(full,target).score<=best.score+.008)continue
        const {apply,score,tail,fraction}=best
        const start=input.at(-1),first=apply(tail[0])
        const extra=tail.map((p,i)=>{
          const q=apply(p),k=Math.max(0,1-i/Math.min(8,tail.length-1))
          return i===0 ? start.slice() : [q[0]+k*(start[0]-first[0]),q[1]+k*(start[1]-first[1])]
        })
        if(extra.length>1)candidates.push({name,score,fraction,extra})
      }
      candidates.sort((a,b)=>a.score-b.score)
      return candidates.filter(c=>c.score<=candidates[0].score+margin).slice(0,max)
    }
  }
  return {point,lengths,sample,normalize,split,compile}
})()
if(typeof module!=='undefined')module.exports=Doodle
