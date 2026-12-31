/* Original hand-authored control points and parametric curves. */
const inkPatterns=(()=>{
  const tau=Math.PI*2, sin=Math.sin,cos=Math.cos
  const loop=(f,n=100)=>Array.from({length:n+1},(_,i)=>f(i*tau/n))
  const polar=(r,a)=>[r*cos(a),r*sin(a)]
  const path=(name,points)=>({name,points})
  return [
    path('قلب',loop(t=>[16*sin(t)**3, -13*cos(t)+5*cos(2*t)+2*cos(3*t)+cos(4*t)])),
    path('ستاره',loop(t=>polar(1-.55*(Math.round(t*10/tau)%2),t-Math.PI/2),10)),
    path('برگ',loop(t=>[cos(t),.48*sin(t)*(1-.32*cos(2*t))])),
    path('گل',loop(t=>polar(.73+.25*cos(6*t),t))),
    path('بی‌نهایت',loop(t=>[sin(t),.44*sin(2*t)])),
    path('مارپیچ',loop(t=>polar(.15+t/6,2.4*t))),
    path('خانه',[[0,4],[0,1],[2,-1],[4,1],[4,4],[2.5,4],[2.5,2.4],[1.5,2.4],[1.5,4],[0,4]]),
    path('درخت',[[0,4],[0,3],[-1.7,3],[-.65,1.5],[-1.3,1.5],[.4,-1],[2.1,1.5],[1.45,1.5],[2.5,3],[.8,3],[.8,4],[0,4]]),
    path('ماه',loop(t=>[cos(t),sin(t)],100).slice(22,79).concat(loop(t=>[.5+.96*cos(t),sin(t)],100).slice(30,71).reverse())),
    path('تاج',[[0,0],[1,1.4],[2,-.4],[3,1.4],[4,0],[3.5,2.5],[.5,2.5],[0,0]]),
    path('کوه',[[0,3],[2,0],[3,1.5],[4,.3],[6,3],[0,3]]),
    path('ماهی',[[0,1],[1,.2],[2,0],[3,.25],[4,1],[5,0],[5,2],[4,1],[3,1.75],[2,2],[1,1.8],[0,1]])
  ]
})()
if(typeof module!=='undefined')module.exports=inkPatterns
