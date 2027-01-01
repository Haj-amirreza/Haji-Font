// All variable outlines and metrics are generated locally. 1000 units per em.
const HandFont = (() => {
  const alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
  const view = (b) => new DataView(b.buffer, b.byteOffset, b.byteLength)
  const pad = (n) => (n + 3) & ~3
  function check(b) {
    const d = view(b)
    let sum = 0
    for (let i = 0; i < b.length; i += 4) sum = (sum + d.getUint32(i)) >>> 0
    return sum
  }
  // Match the model's baseline but keep the author's sample for the selected character.
  function trace(paths, ch) {
    const pts = paths.flat(),
      xs = pts.map((p) => p[0]),
      ys = pts.map((p) => p[1])
    const y = Math.max(...ys),
      x = Math.min(...xs)
    const desc = "gjpqy".includes(ch) ? 6 : 0
    const h = /[aceimnorsuvwxz]/.test(ch) ? 13.6 : 20
    const scale = Math.min(h / (y - Math.min(...ys)), 32 / Math.max(1, Math.max(...xs) - x))
    return paths.map((line) => ({
      width: 2.55,
      path: line.map(([a, b]) => [(a - x) * scale, 20 + desc + (b - y) * scale]),
    }))
  }
  function strokes(c, seed, samples) {
    return samples.get(c) || Hand.write(c, seed)
  }
  function line(text, seed, samples) {
    const lines = []
    let x = 0
    for (const c of text) {
      if (c === " ") {
        x += 10
        continue
      }
      const glyph = strokes(c, seed, samples)
      for (const s of glyph) lines.push({ width: s.width, path: s.path.map(([a, b]) => [a + x, b]) })
      x += Math.max(...glyph.flatMap((s) => s.path.map((p) => p[0]))) + 6
    }
    return lines
  }
  // Round-capped segments with the same winding and OVERLAP_SIMPLE on point zero.
  function outline(lines) {
    const contours = []
    const span = Math.max(1, ...lines.flatMap((s) => s.path.map((p) => p[0])))
    for (const s of lines) {
      const path = s.path.filter((_, i, a) => i % Math.ceil(a.length / 96) === 0 || i === a.length - 1)
      const r = 16 * s.width
      const points = path.map(([a, b]) => [96 + a * Math.min(32, 1150 / span), (20 - b) * 32])
      let a = points[0]
      for (let j = 1; j <= Math.max(1, points.length - 1); j++) {
        const b = points[j] || a
        if (Math.hypot(b[0] - a[0], b[1] - a[1]) < 10 && j < points.length - 1) continue
        const theta = Math.atan2(b[1] - a[1], b[0] - a[0])
        const ring = []
        for (let i = 0; i < 2; i++) {
          const [x, y] = i ? a : b
          for (let k = 0; k <= 5; k++) {
            const angle = theta + Math.PI * (0.5 - i - k / 5)
            ring.push([Math.round(x + r * Math.cos(angle)), Math.round(y + r * Math.sin(angle))])
          }
        }
        contours.push(ring)
        a = b
      }
    }
    return contours
  }
  function build(seed, samples) {
    const tables = Object.fromEntries(
      Object.entries(handTables).map(([tag, b]) => [
        tag,
        Uint8Array.from(atob(b), (c) => c.charCodeAt(0)),
      ]),
    )
    const glyphs = [
      [
        [
          [36, 0],
          [36, 640],
          [406, 640],
          [406, 0],
        ],
        [
          [102, 66],
          [340, 66],
          [340, 574],
          [102, 574],
        ],
      ],
      [],
      ...[...alphabet].map((c) => outline(strokes(c, seed, samples))),
    ]
    const loc = view((tables.loca = new Uint8Array((glyphs.length + 1) * 4))),
      mtx = view((tables.hmtx = new Uint8Array(glyphs.length * 4)))
    let offset = 0,
      maxPts = 0,
      maxN = 0,
      advance = 0,
      right = 999,
      extent = 0,
      xMin = 0,
      yMin = 0,
      xMax = 0,
      yMax = 0,
      total = 0
    const blocks = glyphs.map((contours, index) => {
      loc.setUint32(index * 4, offset)
      if (!contours.length) {
        mtx.setUint16(4 * index, 320)
        total += 320
        return new Uint8Array()
      }
      const pts = contours.flat(),
        xs = pts.map((p) => p[0]),
        ys = pts.map((p) => p[1])
      const bounds = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]
      const [a, b, u, v] = bounds
      const width = u + 56
      total += width
      mtx.setUint16(4 * index, width)
      mtx.setInt16(4 * index + 2, a)
      xMin = index ? Math.min(xMin, a) : a
      yMin = Math.min(yMin, b)
      xMax = Math.max(xMax, u)
      yMax = Math.max(yMax, v)
      advance = Math.max(advance, width)
      right = Math.min(right, width - u)
      extent = Math.max(extent, u)
      maxPts = Math.max(maxPts, pts.length)
      maxN = Math.max(maxN, contours.length)
      const bytes = new Uint8Array(pad(12 + contours.length * 2 + 5 * pts.length)),
        d = view(bytes)
      offset += bytes.length
      let pos = 0
      const word = (n) => {
        d.setInt16(pos, n)
        pos += 2
      }
      word(contours.length)
      bounds.forEach(word)
      let end = -1
      for (const c of contours) word((end += c.length))
      word(0)
      bytes.fill(1, pos, pos + pts.length)
      if (index > 1) bytes[pos] |= 64
      pos += pts.length
      for (const axis of [xs, ys]) axis.forEach((v, i) => word(v - (axis[i - 1] || 0)))
      return bytes
    })
    loc.setUint32(glyphs.length * 4, offset)
    tables.glyf = new Uint8Array(offset)
    blocks.forEach((b, i) => tables.glyf.set(b, loc.getUint32(i * 4)))
    const patch = (tag, p, ...words) => words.forEach((w, i) => view(tables[tag]).setInt16(p + i * 2, w))
    patch("head", 8, 0, 0)
    patch("head", 36, xMin, yMin, xMax, yMax)
    patch("head", 50, 1)
    patch("hhea", 10, advance, 0, right, extent)
    patch("hhea", 34, glyphs.length)
    patch("maxp", 6, maxPts, maxN)
    patch("OS/2", 2, Math.round(total / (glyphs.length - 1)))
    const code = check(tables.glyf).toString(16).padStart(8, "0")
    const encoded = String.fromCharCode(...tables.name)
      .replaceAll("00000000", code)
      .replaceAll("\0".concat("0\0".repeat(7), "0"), [...code].map((c) => "\0" + c).join(""))
    tables.name = Uint8Array.from(encoded, (c) => c.charCodeAt(0))
    const tags = Object.keys(tables).sort(),
      n = tags.length,
      pow = Math.floor(Math.log2(n))
    let pos = 12 + 16 * n
    const out = new Uint8Array(pos + tags.reduce((s, k) => s + pad(tables[k].length), 0)),
      d = view(out)
    d.setUint32(0, 65536)
    ;[n, 16 << pow, pow, n * 16 - (16 << pow)].forEach((w, i) => d.setUint16(4 + i * 2, w))
    let head
    tags.forEach((k, i) => {
      const raw = tables[k],
        p = 12 + i * 16
      if (k === "head") head = pos
      out.set(
        [...k].map((c) => c.charCodeAt(0)),
        p,
      )
      out.set(raw, pos)
      d.setUint32(p + 4, check(out.subarray(pos, pos + pad(raw.length))))
      d.setUint32(p + 8, pos)
      d.setUint32(p + 12, raw.length)
      pos += pad(raw.length)
    })
    d.setUint32(head + 8, 0xb1b0afba - check(out))
    return { out, name: "HajiInk" + code }
  }
  return { trace, build, line }
})()
