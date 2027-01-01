function DeskCharts(root) {
  const { fa, market, summarize, normalize: esc } = DeskModel
  root.innerHTML = `<div class="stack"><h1>آزمون خوانایی اعداد</h1><p>دادهٔ آزمایشی و آفلاین است. قیمت زنده نیست.</p>
 <div class="actions"><button id="smallSet">نمونه</button><button id="largeSet">۱۰۰ هزار رکورد</button><button id="emptySet">بدون داده</button><button id="badSet">نمایش خطا</button></div>
 <div id="statusLine" role="status"></div>
 <div id="finance" class="panel stack"><div class="row" id="stats"></div><canvas id="graph" height="270" role="img" aria-label="روند قیمت و حجم آزمایشی از چپ به راست"></canvas><label>بررسی یک نقطه<input type="range" id="cursor" min="0" value="0"></label><output id="point"></output><h2>تخصیص دارایی</h2><div id="allocation"></div></div>
 <details class="panel"><summary>جایگزینی داده‌ها</summary><p>هر ردیف به ترتیب قیمت و حجم است. سهم دارایی‌ها باید در مجموع صد باشد. وارد کردن داده، آن را محلی نگه می‌دارد.</p><textarea id="json" aria-label="دادهٔ جایگزین JSON" rows="6" dir="ltr"></textarea><button id="applyData">نمایش دادهٔ من</button></details></div>`
  const $ = (id) => document.getElementById(id),
    chart = $("graph"),
    slider = $("cursor")
  let input = null,
    id,
    model
  function paint() {
    if (!input || !model) return
    const w = Math.max(1, chart.clientWidth),
      h = 270,
      dpr = Math.min(window.devicePixelRatio, 2)
    chart.width = w * dpr
    chart.height = h * dpr
    const ctx = chart.getContext("2d")
    ctx.scale(dpr, dpr)
    const { points, min, max, peak } = model
    const dx = w / points.length,
      y = (n) => 165 - (145 * (n - min)) / (max - min || 1)
    ctx.strokeStyle = getComputedStyle(root).getPropertyValue("--accent")
    ctx.fillStyle = ctx.strokeStyle
    ctx.lineWidth = 2
    ctx.beginPath()
    points.forEach((v, i) => {
      const x = (i + 0.5) * dx
      ctx.lineTo(x, y(v.close))
      ctx.fillRect(
        x - dx * 0.4,
        260 - (65 * v.v) / (peak || 1),
        Math.max(1, dx * 0.8),
        (65 * v.v) / (peak || 1),
      )
    })
    ctx.stroke()
    ctx.lineWidth = 1
    ctx.beginPath()
    points.forEach((v, i) => {
      const x = (i + 0.5) * dx
      ctx.moveTo(x, y(v.lo))
      ctx.lineTo(x, y(v.hi))
    })
    ctx.stroke()
    const n = +slider.value,
      [price, vol] = input.rows[n]
    ctx.fillStyle = getComputedStyle(root).color
    ctx.fillRect(Math.min(w - 2, (w * (n + 0.5)) / input.rows.length), 7, 2, 254)
    $("point").textContent = "ردیف " + fa(n + 1) + " · قیمت " + fa(price, 8) + " · حجم " + fa(vol, 2)
  }
  function render() {
    if (!input) return
    const r = (model = summarize(input, Math.max(180, chart.clientWidth)))
    $("finance").hidden = !r
    if (!r) {
      $("statusLine").textContent = "داده‌ای برای نمایش وجود ندارد."
      input = null
      return
    }
    $("statusLine").textContent = fa(input.rows.length) + " ردیف · " + fa(r.points.length) + " ستون تصویری"
    $("stats").innerHTML =
      "<b>قیمت " +
      fa(r.last, 8) +
      '</b><b>تغییر <bdi dir="ltr">' +
      (r.delta > 0 ? "+" : "") +
      fa(r.delta, 2) +
      "٪</bdi></b><b>حجم " +
      fa(r.volume, 2) +
      "</b>"
    $("allocation").innerHTML = r.assets
      .map(
        ([n, v]) =>
          '<div class="row"><span>' +
          esc(n) +
          '</span><meter aria-label="' +
          esc(n) +
          '" min="0" max="100" value="' +
          v +
          '"></meter><b>' +
          fa(v, 2) +
          "٪</b></div>",
      )
      .join("")
    slider.max = input.rows.length - 1
    paint()
  }
  function update(source) {
    clearTimeout(id)
    input = null
    model = null
    $("finance").hidden = true
    $("statusLine").textContent = "در حال آماده‌سازی…"
    id = setTimeout(() => {
      try {
        input = source()
        slider.max = Math.max(0, input.rows.length - 1)
        slider.value = slider.max
        $("finance").hidden = false
        render()
      } catch {
        input = null
        $("finance").hidden = true
        $("statusLine").textContent = "خطا در ساختار، مقدار یا مجموع سهم‌ها. داده را بررسی کنید."
      }
    }, 60)
  }
  $("smallSet").onclick = () => update(() => market())
  $("largeSet").onclick = () => update(() => market(100000))
  $("emptySet").onclick = () => update(() => market(0))
  $("badSet").onclick = () => update(() => ({ rows: [[0, null]] }))
  $("json").value = JSON.stringify(market(8))
  $("applyData").onclick = () => update(() => JSON.parse($("json").value))
  slider.oninput = paint
  chart.onpointerdown = (e) => {
    if (!model) return
    slider.value = Math.floor((e.offsetX / chart.clientWidth) * input.rows.length)
    paint()
  }
  const obs = new ResizeObserver(() => {
    if (input && model) render()
  })
  obs.observe(chart)
  window.addEventListener("desk-theme", paint)
  $("smallSet").click()
  return () => {
    clearTimeout(id)
    obs.disconnect()
    window.removeEventListener("desk-theme", paint)
  }
}
