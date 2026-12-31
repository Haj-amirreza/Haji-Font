const assert = require('node:assert/strict')
const {editorialHints,lexDraft}=require('./rules')
const draft='🌍 من  می روم كتابه من را بگیرم ،بعد می نویسم. «في كتابي»'
let copy=draft
for(let n=0;n<20;n++){
  const [hint]=editorialHints(copy)
  if(!hint)break
  assert.ok(hint.reason.length>10)
  assert.equal(copy.slice(hint.start,hint.end),hint.before)
  copy=copy.slice(0,hint.start)+hint.after+copy.slice(hint.end)
}
assert.equal(copy,'🌍 من می‌روم کتابِ من را بگیرم، بعد می‌نویسم. «في كتابي»')
for(const part of ['https://site.test/كتابي','`كی  می روم`','«كی  می روم»','“كتاب من”','‹كتاب من›','```js\nconst a="كی"\nمی روم\n```']){
  assert.deepEqual(editorialHints('سلام '+part),[])
}
for(const line of ['في كتابي','const x = "سلام  مي"','class Hello { }','let test="من  ي"','رنگه منطق'])assert.deepEqual(editorialHints(line),[])
assert.deepEqual(editorialHints(draft,'ar'),[])
assert.equal(editorialHints('من کتاب ها')[0].after,'‌ها')
for(const src of ['if (ok === 1) return "{"; // }','const n = "سلام"; /* [ */', 'const fn = x => x == 1;']){
  const res=lexDraft(src)
  assert.deepEqual(res.issues,[])
  assert.equal(res.tokens.map(t=>t.value).join(''),src)
}
for(const src of ['if (a = b) {}','[)','"x','/* x','f('])assert.ok(lexDraft(src).issues.length)
console.log("Editorial suggestions, offsets, protected spans and lexical checks passed")
