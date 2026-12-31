const assert=require('node:assert/strict')
const d=require('./core'),bank=require('./patterns')
const match=d.compile(bank)
assert.deepEqual(d.point(120,130,{left:20,top:60,width:200,height:140},1000,700),[500,350])
assert.throws(()=>d.point(0,0,{width:0,height:1},1,1))
assert.deepEqual(d.sample([[0,0],[0,0],[3,0],[3,1]],5),[[0,0],[1,0],[2,0],[3,0],[3,1]])
assert.deepEqual(d.split([[0,0],[4,0],[4,4]],.75),[[[0,0],[4,0],[4,2]],[[4,2],[4,4]]])
for(const item of bank){
  for(const fraction of [.36,.52,.62,.80]){
    const [head,tail]=d.split(item.points,fraction)
    const scaled=head.map(([x,y])=>[x*3+100,y*3-70])
    const original=JSON.stringify(scaled)
    const result=match(scaled)[0]
    assert.equal(result.name,item.name)
    assert.equal(result.fraction,fraction)
    assert.equal(JSON.stringify(scaled),original)
    assert.deepEqual(result.extra[0],scaled.at(-1))
    assert.equal(result.extra.length,tail.length)
    result.extra.forEach(([x,y],i)=>{
      assert.ok(Math.hypot(x-tail[i][0]*3-100,y-tail[i][1]*3+70)<1e-5)
    })
    const noisy=d.sample(head,103).map(([x,y],i)=>[x+.004*Math.sin(i),y+.004*Math.cos(i)])
    assert.ok(match(noisy).some(x=>x.name===item.name),item.name)
  }
  assert.deepEqual(match(item.points),[])
}
for(const input of [[],[[1,1]],[[2,1],[3,1],[4,1]],[[1,1],[1,1],[1,1]],[[1,0],[4,6],[1,2],[8,7],[3,4],[9,-4],[2,4]]]){
  assert.deepEqual(match(input),[])
}
const ambiguous=d.compile([bank[0],{...bank[0],name:'گزینهٔ دیگر'}])
assert.equal(ambiguous(d.split(bank[0].points,.54)[0]).length,2)
console.log('48 prefixes, transforms, resampling, noise, ambiguity and abstention passed')
