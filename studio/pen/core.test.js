const assert = require("node:assert/strict")
const h = require("./model.js")
const t = require("./typing.js")
assert.equal(h.labels.length, 55)
assert.equal(atob(require("./weights.js")).length, 1960)
assert.deepEqual(h.write("Haji Font 2026", 7), h.write("Haji Font 2026", 7))
assert.notDeepEqual(h.write("Haji", 7), h.write("Haji", 8))
assert.throws(() => h.write("سلام", 4))
for (let seed = 0; seed < 128; seed++) {
  const paths = h.write("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789", seed)
  assert.ok(paths.length >= 62)
  for (const line of paths) for (const [x, y] of line.path) assert.ok(Number.isFinite(x + y))
}
assert.equal(t.options("pelas")[0].word, "please")
assert.equal(t.options("سلما")[0].word, "سلام")
assert.equal(
  t.options("کاتب", "کتاب", true).some((x) => x.word === "کتاب"),
  true,
)
assert.equal(
  t.options("هبرت", "بهتر").some((x) => x.word === "بهتر"),
  true,
)
assert.deepEqual(
  t
    .options("loeh")
    .map((x) => x.word)
    .sort(),
  ["hello", "hole"],
)
for (const s of ["سلام", "https://pelas", "«سلما»", "let x", "a@b.c", "a=false", "💡"])
  assert.deepEqual(t.options(s), [])
console.log("128 styles × 62 ASCII characters, invalid input, Persian/English suggestions and ambiguity OK")
for (const [label, expected] of Object.entries(require("./denoise.json"))) {
  const got = h.denoise(
    Array.from({ length: 21 }, (_, i) => i * 0.017 - 0.23),
    +label,
  )
  for (let i = 0; i < 21; i++) assert.ok(Math.abs(got[i] - expected[i]) < 1e-10)
}
