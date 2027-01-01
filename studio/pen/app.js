function PenStudio(desk, tab) {
  const { root, save, toast } = desk
  const { icon } = DeskDesign,
    { fa, normalize: esc } = DeskModel
  const $ = (id) => document.getElementById(id)
  const entries = [
    ["hand", "signature", "دست‌خط"],
    ["type", "keyboard", "اصلاح تایپ"],
    ["movie", "film", "حرکت قلم"],
    ["maker", "image", "پوستر، چاپ و ویدیو"],
    ["atlas", "layers", "اطلس ۵۵"],
    ["doodle", "paintbrush", "تکمیل نقاشی"],
    ["arcade", "gamepad-2", "آرکید"],
    ["editor", "square-pen", "نگارش فارسی"],
    ["syntax", "square-terminal", "تحلیل کد"],
    ["archive", "library-big", "بانک نمونه‌ها"],
    ["classic", "folder", "نسخهٔ کلاسیک"],
  ]
  const more = [
    ["lab", "flask-conical", "خوانایی"],
    ["compare", "columns-2", "مقایسه"],
    ["reader", "book-open", "مطالعه"],
    ["numbers", "chart-no-axes-column", "نمودارها"],
    ["controls", "settings", "تنظیمات"],
    ["admin", "settings-2", "مدیریت"],
    ["verify", "badge-check", "تطبیق فایل"],
  ]
  const current = entries.find((x) => x[0] === tab)
  // Compact nav-pills list adapted from Bootstrap 5.3.3 Sidebars.
  const directory = ([id, i, t], url = "studio/" + id) => `<a href="#${url}">${icon(i)}${t}</a>`
  if (!current) {
    root.innerHTML = `<h1>استودیو</h1><div class="launch section">${entries.map((x) => directory(x)).join("")}</div><h2>ابزارهای کارگاه</h2><nav class="section" aria-label="ابزارها"><ul class="nav nav-pills flex-column mb-auto">${more.map(([id, n, t]) => `<li class="nav-item"><a href="#${id}" class="nav-link">${icon(n)}${t}</a></li>`).join("")}</ul></nav>`
    return () => {}
  }
  root.innerHTML = `<div class="row"><h1>${current[2]}</h1><a href="#studio">همهٔ ابزارها ${icon("arrow-left")}</a></div><div class="section" id="workbench"></div>`
  const area = $("workbench")
  if (tab === "movie") {
    area.innerHTML = `<div class="studioGrid"><div class="work"><h2>از منحنی تا حرف</h2><p>پنج قلم فارسی در قاب عمودی. مسیر دور حروف با شکل‌دهی هرف‌باز و انیمیشن Manim ساخته شده است.</p><a download="Haji-Five.mp4" id="saveFilm">${icon("download")} دریافت MP4</a></div><video playsinline controls preload="metadata" aria-label="نمایش پنج قلم"></video></div>`
    $("saveFilm").href = area.querySelector("video").src = "data:video/mp4;base64,{{REEL}}"
    return () => area.querySelector("video").pause()
  }
  if (tab === "type") {
    area.innerHTML = `<section class="work stack"><h2>تایپ هم‌زمان</h2><label>یک کلمه بنویس یا کلیدهای حروفش را با هم فشار بده<input id="typo" dir="auto" maxlength="28" value="pelas" autocomplete="off" spellcheck="false"></label><div class="actions"><button id="faTry">سلما</button><button id="enTry">pelas</button><button id="backword" disabled>${icon("undo-2")} واگرد</button></div><div id="options" role="status"></div><label>واژه‌های دلخواه با فاصله<textarea id="extra" maxlength="700" rows="2"></textarea></label><small>واژه‌نامه محدود است. پیشنهادها تنها با انتخاب تو جایگزین می‌شوند. برای جمله از ابزار نگارش فارسی استفاده کن.</small><a href="#studio/editor">نگارش فارسی</a></section>`
    const input = $("typo"),
      choices = $("options")
    let last = ""
    function update(chord = false) {
      const options = Chords.options(input.value, $("extra").value, chord)
      choices.innerHTML =
        (chord ? "کلیدهای هم‌زمان · " : "") +
        (options.length
          ? options
              .map(
                ({ word, same }) =>
                  `<button data-word="${esc(word)}"><bdi>${esc(word)}</bdi> · ${same ? "حروف یکسان با ترتیب یا تکرار متفاوت" : "یک تغییر املایی"}</button>`,
              )
              .join("")
          : "پیشنهادی ندارم.")
    }
    function reset() {
      last = ""
      $("backword").disabled = true
      update()
    }
    Chords.attach(input, update)
    input.oninput = reset
    $("extra").oninput = () => update()
    $("faTry").onclick = () => {
      input.value = "سلما"
      reset()
    }
    $("enTry").onclick = () => {
      input.value = "pelas"
      reset()
    }
    choices.onclick = (e) => {
      const b = e.target.closest("[data-word]")
      if (b) {
        last = input.value
        input.value = b.dataset.word
        $("backword").disabled = false
        choices.textContent = "پذیرفته شد."
      }
    }
    $("backword").onclick = () => {
      input.value = last
      reset()
    }
    update()
    return () => {}
  }
  if (tab !== "hand") {
    const id = ["maker", "atlas", "editor", "syntax"].includes(tab) ? "next" : tab
    area.innerHTML = `<iframe class="embedded" title="${current[2]}" allow="fullscreen"></iframe><button id="portable">${icon("download")} دریافت نسخهٔ مستقل این ابزار</button>`
    const frame = area.querySelector("iframe")
    const html = JSON.parse($("part-" + id).textContent)
    // The original studio attaches tab listeners after asynchronous font loading.
    // Preselect its tab before setupTri runs, even on a slow device.
    const active = { atlas: "tAtlas", editor: "tCopy", syntax: "tCode" }[tab]
    let source = html
    if (active)
      source = source
        .replace('aria-selected="true"', 'aria-selected="false"')
        .replace('id="' + active + '" role="tab"', 'id="' + active + '" role="tab" aria-selected="true"')
    if (tab === "maker")
      source = source.replace(
        ".then(boot).then(()=>startLab())",
        ".then(boot).then(()=>startLab()).then(()=>window.scrollTo(0,document.getElementById('studio').getBoundingClientRect().top+scrollY))",
      )
    frame.srcdoc = source
    $("portable").onclick = () => save(new Blob([html], { type: "text/html" }), "Haji-" + id + ".html")
    return () => {
      frame.onload = null
      frame.remove()
    }
  }
  area.innerHTML = `<div class="studioGrid"><section class="work stack"><h2>متن دست‌نویس</h2>
 <canvas id="written" width="1400" height="420" aria-label="خروجی دست‌خط لاتین"></canvas>
 <label>حروف و ارقام انگلیسی<input id="handText" dir="ltr" maxlength="36" value="Haji Font 2026"></label>
 <div class="actions"><button id="roll">${icon("shuffle")} سبک دیگر</button><button id="trace">${icon("play")} حرکت قلم</button><button id="handSave">${icon("download")} PNG</button></div>
 <output id="handState"></output><small>این مدل کوچک برای لاتین آموزش دیده است. متن فارسی را در بخش پوستر و ویدیو بساز.</small></section>
 <section class="work stack"><h2>سبک خودت را امتحان کن</h2>
 <label>همین نویسه را در کادر بنویس<input dir="ltr" id="letter" value="4" maxlength="1"></label>
 <canvas id="hint" width="500" height="320" aria-label="محل کشیدن نویسه با لمس، قلم یا ماوس"></canvas>
 <div class="actions"><button id="fitHand" class="primary">${icon("sparkles")} یافتن سبک</button><button id="rub">${icon("eraser")} پاک کردن</button></div>
 <small>شباهت تصویر با ۱۲۸ نمونه روی همین دستگاه سنجیده می‌شود. نتیجه تقریبی است و مدل دوباره آموزش نمی‌بیند.</small></section></div>`
  let seed = 7,
    strokes = [],
    raf = 0,
    job = 0,
    paths = [],
    pointer = null
  const hint = $("hint"),
    ctx = hint.getContext("2d"),
    paper = $("written"),
    msg = $("handState"),
    field = $("handText")
  function render(animate = false) {
    cancelAnimationFrame(raf)
    const valid = /^[a-zA-Z0-9 ]+$/.test(field.value) && field.value.trim()
    $("handSave").disabled = $("trace").disabled = !valid
    strokes = valid ? Hand.write(field.value, seed) : []
    msg.textContent = valid ? "سبک شمارهٔ " + fa(seed) : "فقط حروف و ارقام انگلیسی و فاصله وارد کن."
    if (!valid || !animate || !desk.state.effects || matchMedia("(prefers-reduced-motion: reduce)").matches)
      return Hand.draw(paper, strokes)
    const start = performance.now()
    function frame(time) {
      const f = Math.max(0, Math.min(1, (time - start) / 1850))
      Hand.draw(paper, strokes, f)
      if (f < 1) raf = requestAnimationFrame(frame)
    }
    raf = requestAnimationFrame(frame)
  }
  field.oninput = () => render()
  $("roll").onclick = () => {
    job++
    seed = (seed + 37) % 128
    render(true)
  }
  $("trace").onclick = () => render(true)
  $("handSave").onclick = () => {
    render()
    paper.toBlob((b) => b && save(b, "Haji-Hand-" + seed + ".png"))
  }
  function add(e) {
    const b = hint.getBoundingClientRect(),
      x = ((e.clientX - b.left) * hint.width) / b.width,
      y = ((e.clientY - b.top) * hint.height) / b.height
    const line = paths.at(-1),
      prev = line.at(-1) || [x, y]
    line.push([x, y])
    ctx.lineWidth = 16
    ctx.lineCap = "round"
    ctx.beginPath()
    ctx.moveTo(...prev)
    ctx.lineTo(x, y)
    ctx.stroke()
  }
  hint.onpointerdown = (e) => {
    if (pointer !== null || paths.length >= 40) return
    job++
    pointer = e.pointerId
    hint.setPointerCapture(pointer)
    paths.push([])
    add(e)
  }
  hint.onpointermove = (e) => {
    if (pointer === e.pointerId && paths.at(-1).length < 1200) add(e)
  }
  hint.onlostpointercapture =
    hint.onpointerup =
    hint.onpointercancel =
      (e) => {
        if (e.pointerId === pointer) pointer = null
      }
  $("rub").onclick = () => {
    job++
    paths = []
    pointer = null
    ctx.clearRect(0, 0, hint.width, hint.height)
    render()
  }
  $("letter").oninput = () => {
    job++
    render()
  }
  $("fitHand").onclick = async () => {
    const ch = $("letter").value
    if (!/^[a-zA-Z0-9]$/.test(ch) || paths.flat().length < 3)
      return toast("یک حرف یا رقم انگلیسی بنویس و آن را در کادر بکش.")
    const id = ++job
    const c = document.createElement("canvas")
    c.width = c.height = 36
    const g = c.getContext("2d", { willReadFrequently: true })
    function mask(lines) {
      Hand.draw(c, lines)
      return g.getImageData(0, 0, 36, 36).data
    }
    const pts = paths.flat(),
      minX = Math.min(...pts.map((p) => p[0])),
      minY = Math.min(...pts.map((p) => p[1]))
    const height = Math.max(...pts.map((p) => p[1])) - minY
    if (height < 18) return toast("نمونه را بزرگ‌تر بنویس.")
    const input = mask(
      paths.map((path) => ({
        path: path.map(([x, y]) => [((x - minX) * 20) / height, ((y - minY) * 20) / height]),
        width: 3,
      })),
    )
    let best = Infinity,
      choice = 0
    for (let k = 0; k < 128; k++) {
      if (k % 8 === 0) {
        msg.textContent = "مقایسهٔ سبک‌ها · " + fa(k) + " از ۱۲۸"
        await new Promise((r) => setTimeout(r, 0))
      }
      if (id !== job) return
      const trial = mask(Hand.write(ch, k))
      let diff = 0
      for (let j = 3; j < trial.length; j += 4) diff += Math.abs(input[j] - trial[j])
      if (diff < best) {
        best = diff
        choice = k
      }
    }
    seed = choice
    render(true)
  }
  render()
  return () => {
    job++
    cancelAnimationFrame(raf)
  }
}
