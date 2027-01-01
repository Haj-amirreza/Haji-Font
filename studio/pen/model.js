// Browser adaptation of tiny-handwriting-diffusion, MIT, (c) 2026 shaunikm.
// Uses a different seeded Gaussian source and draws the two strokes separately.
const Hand = (() => {
  const packed = atob(typeof module === "undefined" ? penBytes : require("./weights.js"))
  const weights = Float64Array.from(
    { length: 3920 },
    (_, i) => (Math.floor(packed.charCodeAt(i % 1960) / (i < 1960 ? 1 : 9)) % 9) - 4,
  )
  const labels = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabdefghijklmnpqrtuy"
  const clamp = (v, l = 0, h = 1) => Math.min(h, Math.max(l, v))
  function noise(seed) {
    let x = (seed + 1) >>> 0
    const uniform = () => ((x = (Math.imul(x, 1664525) + 1013904223) >>> 0) + 1) / 4294967297
    return () => Math.sqrt(-2 * Math.log(uniform())) * Math.cos(2 * Math.PI * uniform())
  }
  function denoise(x, label) {
    const hidden = new Float64Array(40)
    for (let t = 0; t < 32; t++) {
      for (let j = 0; j < 40; j++) {
        let v = weights[(22 + label) * 40 + j] * 4.35 + t * 0.105 * weights[21 * 40 + j]
        for (let i = 0; i < 21; i++) v += x[i] * weights[i * 40 + j]
        hidden[j] = Math.max(0, v)
      }
      for (let i = 0; i < 21; i++) {
        const shift = (Math.floor(Math.max(i - 5, 0) / 2) * 4) / 7
        const dt = clamp(((t + 1) * 5) / 32 - shift) - clamp((t * 5) / 32 - shift)
        if (!dt) continue
        let delta = 0
        for (let j = 0; j < 40; j++) delta += weights[(77 + i) * 40 + j] * hidden[j]
        x[i] += delta * (0.0001615 - 0.0000033 * t) * dt * 32
      }
    }
    return x
  }
  function smooth(line) {
    const out = []
    for (let i = 0; i <= line.length * 10; i++) {
      const t = i / 10
      let x = 0,
        y = 0
      for (let k = 0; k < 20; k++) {
        const u = clamp(t - 1 + k / 20, 0, line.length - 1)
        const a = line[Math.floor(u)],
          b = line[Math.ceil(u)],
          f = u % 1
        x += (a[0] * (1 - f) + b[0] * f) / 20
        y += (a[1] * (1 - f) + b[1] * f) / 20
      }
      out.push([x, y])
    }
    return out
  }
  function write(text, seed) {
    const rng = noise(seed),
      hand = Array.from({ length: 6 }, () => rng()),
      strokes = []
    let pen = 0
    for (const c of text) {
      if (c === " ") {
        pen += 10
        continue
      }
      const index = labels.indexOf("cosvwxz".includes(c) ? c.toUpperCase() : c)
      if (index < 0) throw Error("فقط حروف و ارقام انگلیسی و فاصله")
      const local = noise(1024 * seed + c.charCodeAt(0) + 141)
      const x = Array.from({ length: 21 }, (_, i) => (i < 5 ? 0.2 : 0.1) * (0.81 * rng() + 0.59 * local()))
      for (let i = 0; i < 3; i++) x[i] = x[i] * [0.23, 0.91, 0.32][i] + hand[i] * [0.3, 0.15, 0.19][i]
      denoise(x, index)
      const p = Array.from({ length: 8 }, (_, i) => [
        x[5 + i * 2] * (clamp(x[1], -0.75, 1.48) / 2 + 0.76) + (x[6 + i * 2] * x[0]) / 2,
        x[6 + i * 2],
      ])
      const n = x[4] < 0 ? 6 : 2,
        end = p[8 - n / 2]
      for (let i = 0; i < 8; i++) if (Math.hypot(p[i][0] - end[0], p[i][1] - end[1]) < 0.45) p[i] = end
      if (n === 2) {
        const [a, b, c] = p,
          dx = b[0] - a[0],
          dy = b[1] - a[1]
        const u = clamp(((c[0] - a[0]) * dx + (c[1] - a[1]) * dy) / (dx * dx + dy * dy + 1e-9))
        p[2] = [a[0] + u * dx, a[1] + u * dy]
      }
      const lines = [smooth(p.slice(0, n))]
      if (n === 2 || x[3] > 0) lines.push(smooth(p.slice(n)))
      const pts = lines.flat(),
        xs = pts.map((a) => a[0]),
        ys = pts.map((a) => a[1])
      const kind = c >= "a" ? +"01010121431100022004000020"[c.charCodeAt(0) - 97] : 1
      const bottom = Math.max(...ys),
        left = Math.min(...xs)
      const scale = [13.6, 20, 19.6, 25.6, 17][kind] / Math.max(0.01, bottom - Math.min(...ys))
      const width = 2 * (1.53 + 0.254 * clamp(x[2], -0.75, 1.48))
      for (const path of lines)
        strokes.push({
          path: path.map(([a, b]) => [
            pen + (a - left) * scale,
            20 + (kind === 2 || kind === 3 ? 6 : 0) + (b - bottom) * scale,
          ]),
          width,
        })
      pen += scale * (Math.max(...xs) - left) + width + 1.8 + 0.45 * hand[4]
    }
    return strokes
  }
  function draw(canvas, strokes, fraction = 1) {
    const ctx = canvas.getContext("2d")
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    const points = strokes.flatMap((s) => s.path)
    if (!points.length) return
    const bounds = (i) => {
      const data = points.map((p) => p[i])
      return [Math.min(...data), Math.max(...data)]
    }
    const [l, r] = bounds(0),
      [t, b] = bounds(1),
      zoom = Math.min(canvas.width / (r - l + 10), canvas.height / (b - t + 10))
    ctx.save()
    ctx.translate(canvas.width / 2, canvas.height / 2)
    ctx.scale(zoom, zoom)
    ctx.translate(-(l + r) / 2, -(t + b) / 2)
    ctx.strokeStyle = "#161923"
    ctx.lineCap = "round"
    ctx.lineJoin = "round"
    let left = Math.ceil(points.length * fraction)
    for (const { path, width } of strokes) {
      ctx.lineWidth = width
      ctx.beginPath()
      for (const [a, b] of path.slice(0, left)) ctx.lineTo(a, b)
      ctx.stroke()
      left -= path.length
      if (left <= 0) break
    }
    ctx.restore()
  }
  return { write, denoise, draw, labels }
})()
if (typeof module !== "undefined") module.exports = Hand
