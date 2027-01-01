/* Data utilities are independent of the UI and never contact a server. */
const DeskModel = (() => {
  const digits = (s) => String(s).replace(/[۰-۹٠-٩]/g, (d) => String(d.charCodeAt(0) & 15))
  const key = (s) =>
    digits(s)
      .trim()
      .toLowerCase()
      .replace(/ك/g, "ک")
      .replace(/[يى]/g, "ی")
      .replace(/[\s\u200cـَ-ْ]/g, "")
  function iban(s) {
    const v = digits(s).toUpperCase().replace(/[\s-]/g, "")
    if (!/^IR\d{24}$/.test(v) || /^0+$/.test(v.slice(4))) return false
    let r = 0
    for (const n of v.slice(4) + "1827" + v.slice(2, 4)) r = (r * 10 + Number(n)) % 97
    return r === 1 && +v.slice(2, 4) >= 2 && +v.slice(2, 4) <= 98
  }
  const otp = (v) => /^\d{6}$/.test(digits(v))
  const fa = (n, d = 0) => Number(n).toLocaleString("fa-IR", { maximumFractionDigits: d })
  const date = (d) =>
    new Intl.DateTimeFormat("fa-IR-u-ca-persian", {
      day: "numeric",
      month: "long",
      year: "numeric",
      timeZone: "UTC",
    }).format(d)
  const normalize = (s) =>
    String(s).replace(
      /[&<>"']/g,
      (k) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[k],
    )
  const filter = (items, s = "", tag = "", base = "") =>
    items.filter(
      (f) =>
        (!tag || f.tag === tag) &&
        (!base || base === f.base) &&
        key(
          [
            f.id,
            f.name,
            f.base,
            f.note,
            f.tag,
            f.style,
            ...Object.keys(f.files),
            ...Object.values(f.files),
          ].join(" "),
        ).includes(key(s)),
    )
  function market(count = 180) {
    const rows = []
    for (let i = 0; i < count; i++)
      rows.push([
        Math.round(5200 + 340 * Math.cos(i * 0.083) + (i * 800) / count + 96 * Math.cos(i * 0.38)),
        80 + ((i * 137) % 221),
      ])
    return {
      rows,
      assets: [
        ["کوین الف", 54],
        ["کوین ب", 29],
        ["نقد", 17],
      ],
    }
  }
  // Aggregate in time buckets. Each preserves extrema, close and total volume.
  function summarize({ rows, assets }, width = 500) {
    if (!Array.isArray(rows) || rows.length > 300000)
      throw Error("جدول باید حداکثر ۳۰۰ هزار ردیف داشته باشد.")
    if (!rows.length) return null
    if (
      !Array.isArray(assets) ||
      !assets.length ||
      assets.length > 8 ||
      assets.some(
        (p) =>
          !Array.isArray(p) ||
          typeof p[0] !== "string" ||
          !p[0].trim() ||
          p[0].length > 40 ||
          !Number.isFinite(p[1]) ||
          p[1] < 0 ||
          p[1] > 100,
      ) ||
      Math.abs(assets.reduce((s, p) => s + p[1], 0) - 100) > 0.01
    )
      throw Error("مجموع سهم دارایی‌ها باید ۱۰۰ باشد.")
    const step = Math.ceil(rows.length / Math.max(1, Math.floor(width))),
      points = []
    let max = -Infinity,
      min = Infinity,
      volume = 0,
      peak = 0
    for (let i = 0; i < rows.length; i++) {
      const row = rows[i]
      if (
        !Array.isArray(row) ||
        row.length !== 2 ||
        row.some((n) => !Number.isFinite(n) || n < 0 || n > 1e14) ||
        row[0] < 1e-8
      )
        throw Error("مقدار قیمت یا حجم نامعتبر است.")
      const [price, v] = row
      if (i % step === 0) points.push({ lo: price, hi: price, v: 0 })
      const b = points.at(-1)
      b.lo = Math.min(b.lo, price)
      b.hi = Math.max(b.hi, price)
      b.close = price
      b.v += v
      peak = Math.max(peak, b.v)
      min = Math.min(min, price)
      max = Math.max(max, price)
      volume += v
    }
    const last = rows.at(-1)[0]
    return { points, assets, max, min, volume, peak, last, delta: (last / rows[0][0] - 1) * 100 }
  }
  // Stored ZIP entries for already compressed WOFF2 data. No third-party runtime.
  function archive(entries) {
    const encoder = new TextEncoder(),
      body = [],
      central = []
    let start = 0,
      dir = 0
    const word = (v, n = 4) => Array.from({ length: n }, (_, i) => (v >>> (8 * i)) & 255)
    for (const [name, data] of entries) {
      const filename = encoder.encode(name),
        bytes = typeof data === "string" ? encoder.encode(data) : data
      let crc = -1
      for (const b of bytes) {
        crc ^= b
        for (let j = 0; j < 8; j++) crc = (crc >>> 1) ^ (crc & 1 ? 0xedb88320 : 0)
      }
      const head = [
        20,
        0,
        0,
        8,
        0,
        0,
        0,
        0,
        33,
        92,
        ...word(~crc),
        ...word(bytes.length),
        ...word(bytes.length),
        ...word(filename.length, 2),
        0,
        0,
      ]
      const a = Uint8Array.of(80, 75, 3, 4, ...head, ...filename)
      const c = Uint8Array.of(
        80,
        75,
        1,
        2,
        20,
        0,
        ...head,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        0,
        ...word(start),
        ...filename,
      )
      body.push(a, bytes)
      central.push(c)
      start += a.length + bytes.length
      dir += c.length
    }
    const count = word(central.length, 2)
    return new Blob(
      [
        ...body,
        ...central,
        Uint8Array.of(80, 75, 5, 6, 0, 0, 0, 0, ...count, ...count, ...word(dir), ...word(start), 0, 0),
      ],
      { type: "application/zip" },
    )
  }
  return { fa, key, normalize, digits, iban, otp, date, filter, market, summarize, archive }
})()
if (typeof module !== "undefined") module.exports = DeskModel
