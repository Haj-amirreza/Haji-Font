// An explicit single-word field. No document/system key recording.
const Chords = (() => {
  const words =
    "please hello hole help thank thanks world type font studio design game code text video play write letter save apple style word سلام سلامت فارسی کتاب کتابخانه فونت حاجی برش پیکسل کادر روا ضرب رابط کاربری بازی تصویر پوستر ریلز آموزش مدرسه دست خط دست‌خط متن فیلم زیرنویس حرکت قلم امروز درست صفحه نمایش هستم انسان سلامتی تایپ برنامه نوشته پنجره جمله طراحی انتخاب اندازه خوانایی نمونه دوست دوستان خانه ایران ایرانی اندازه برنامه‌نویسی".split(
      " ",
    )
  const valid = (s) => /^(?:[a-zA-Z]{2,28}|[\u0621-\u063A\u0641-\u064Aپچژگکی\u200c]{2,28})$/.test(s)
  const norm = (s) =>
    s
      .toLowerCase()
      .replace(/ك/g, "ک")
      .replace(/ي/g, "ی")
      .replace(/\u200c/g, "")
  const signature = (s) => [...new Set(s)].sort().join("")
  function distance(a, b) {
    const d = Array.from({ length: a.length + 1 }, (_, i) =>
      Array.from({ length: b.length + 1 }, (_, j) => (i ? (j ? 0 : i) : j)),
    )
    for (let i = 1; i <= a.length; i++)
      for (let j = 1; j <= b.length; j++) {
        d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + Number(a[i - 1] !== b[j - 1]))
        if (i >= 2 && j >= 2 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1])
          d[i][j] = Math.min(d[i][j], d[i - 2][j - 2] + 1)
      }
    return d[a.length][b.length]
  }
  function options(text, extra = "", chord = false) {
    if (!valid(text)) return []
    const dict = [...new Set([...words, ...extra.split(/\s+/).slice(0, 120).filter(valid)])],
      a = norm(text)
    if (!chord && dict.some((w) => norm(w) === a)) return []
    return dict
      .map((word) => {
        const same = signature(norm(word)) === signature(a)
        return { word, same, d: distance(a, norm(word)) }
      })
      .filter((o) => o.word !== text && (o.same || (!chord && a.length >= 4 && o.d <= 1)))
      .sort((a, b) => Number(b.same) - Number(a.same) || a.d - b.d)
      .slice(0, 4)
  }
  function attach(field, update) {
    const held = new Set()
    let start = 0,
      raw = "",
      ok = false
    field.onkeydown = (e) => {
      if (
        e.repeat ||
        e.isComposing ||
        e.metaKey ||
        e.ctrlKey ||
        e.altKey ||
        !valid(e.key + e.key) ||
        e.key.length !== 1
      ) {
        ok = false
        return
      }
      if (!held.size) {
        start = e.timeStamp
        raw = ""
        ok = !field.value || field.selectionEnd - field.selectionStart === field.value.length
      }
      if (e.timeStamp - start > 100 || held.has(e.code)) ok = false
      held.add(e.code)
      raw += e.key
    }
    field.onkeyup = (e) => {
      if (held.delete(e.code) && !held.size && ok && raw.length >= 2 && raw === field.value) update(true)
    }
    field.onblur = () => held.clear()
  }
  return { options, attach, distance }
})()
if (typeof module !== "undefined") module.exports = Chords
