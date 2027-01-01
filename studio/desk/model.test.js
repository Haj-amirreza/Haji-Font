const assert = require("node:assert/strict")
const m = require("./model")
assert.equal(m.iban("IR۰۶۲۹۶۰۰۰۰۰۰۰۱۰۰۳۲۴۲۰۰۰۰۱"), true)
assert.equal(m.iban("IR062960000000100324200002"), false)
assert.equal(m.iban("IR06!2960000000100324200001"), false)
assert.equal(m.otp("۹۸۷٦٥٤"), true)
assert.equal(m.otp("1234a5"), false)
assert.equal(m.key("مي كند"), "میکند")
assert.match(m.date(new Date("2025-03-21")), /۱ فروردین ۱۴۰۴/)
const source = m.market(100000),
  data = m.summarize(source, 320)
assert.ok(data.points.length <= 320)
assert.equal(
  data.volume,
  source.rows.reduce((s, a) => s + a[1], 0),
)
assert.equal(Math.max(...data.points.map((p) => p.hi)), data.max)
assert.equal(m.summarize(m.market(0)), null)
assert.throws(() => m.summarize({ rows: [[2, 1]], assets: [["a", 99]] }))
assert.throws(() => m.summarize({ rows: [[2, NaN]], assets: [["a", 100]] }))
assert.equal(m.normalize("<i>"), "&lt;i&gt;")
console.log("RTL, dates, input validation, chart reduction and invalid datasets passed")
