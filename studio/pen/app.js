function PenStudio(desk, tab) {
  const { root, save, toast } = desk
  const { icon } = DeskDesign,
    { fa, normalize: esc } = DeskModel
  const $ = (id) => document.getElementById(id)
  const entries = [
    ["help", "book-open", "راهنمای قلم‌ها"],
    ["picture", "image", "فونت تصویرساز"],
    ["hand", "signature", "ساخت فونت دست‌خط"],
    ["type", "keyboard", "اصلاح تایپ"],
    ["movie", "film", "حرکت قلم"],
    ["maker", "image", "پوستر، چاپ و ویدیو"],
    ["atlas", "layers", "اطلس ۵۵"],
    ["doodle", "paintbrush", "تکمیل نقاشی"],
    ["plain", "square-pen", "ساده‌نویسی فارسی"],
    ["markup", "square-pen", "نشانه · Markdown"],
    ["maze", "gamepad-2", "هزارتو"],
    ["arcade", "gamepad-2", "آرکید"],
    ["editor", "square-pen", "نگارش فارسی"],
    ["syntax", "square-terminal", "تحلیل کد"],
    ["inspiration", "library-big", "بانک الهام"],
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
  if (!current) {
    const group = (title, ids) =>
      `<h2>${title}</h2><div class="toolGrid">${ids
        .map((id) => {
          const [, i, t] = entries.find((x) => x[0] === id)
          return Motion("studio/" + id, i, t)
        })
        .join("")}</div>`
    root.innerHTML = `<div class="row"><h1>استودیو</h1><a href="#studio/help">راهنمای قلم‌ها</a></div>
    ${group("ابزارهای هوشمند", ["hand", "doodle", "picture", "maker", "type", "editor"])}
    ${group("کد و نگارش", ["syntax", "markup", "plain"])}
    <div class="actions"><a href="#font/Proof">قلم زیرخط نگارشی</a><a href="#font/SignalCode">قلم کد رنگی</a></div>
    ${group("فونت‌های بازی‌دار", ["maze", "arcade"])}
    ${group("گالری و نسخه‌ها", ["movie", "atlas", "inspiration", "archive", "classic"])}
    <h2>ابزارهای کارگاه</h2><nav class="toolGrid" aria-label="ابزارها">${more.map((row) => Motion(...row)).join("")}</nav>`
    return () => {}
  }
  root.innerHTML = `<div class="row"><h1>${current[2]}</h1><a href="#studio">همهٔ ابزارها ${icon("arrow-left")}</a></div><div class="section" id="workbench"></div>`
  const area = $("workbench")
  if (tab === "inspiration") {
    Inspiration(area, desk)
    return () => {}
  }
  if (tab === "picture") return Picture(area, save, toast)
  if (tab === "help") {
    area.innerHTML = `<section class="panel stack signGuide" id="guideIndex">
      <h2>انتخاب و امتحان قلم</h2>
      <p>از <a href="#fonts">کتابخانه</a> روی نام یک قلم بزن. در صفحهٔ قلم، اندازه و وزن پیشنهادی را ببین و زیر «هر وزن با متن شما» یک جمله بنویس. برای بررسی اتصال حروف و نیم‌فاصله از «پنج‌شنبه به خانه برمی‌گردیم» استفاده کن.</p>
      <div class="actions"><a href="#font/Nabz">نبض برای تیتر</a><a href="#font/Hoosha">هوشا برای متن</a><a href="#font/IranBlock">ایران برای نشان</a><a href="#font/Ravaq">رواق برای خوشنویسی</a></div>
      <h2>مقایسهٔ نسخه‌ها</h2>
      <p>صفحهٔ <a href="#font/Parseh">پارسه</a>، <a href="#font/Mahoor">ماهور</a> یا <a href="#font/Taq">طاق</a> را باز کن. در «میز مقایسه» یک متن بنویس، دکمهٔ وزن را بزن و برای تغییر اندازه دستگیره را بکش. نسخهٔ ریز را از ۱۸ تا ۲۴ پیکسل و تیتر را بالای ۴۸ پیکسل ببین. برای ۱۲ قلم قبلی نسخهٔ اول و دوم کنار هم در دسترس‌اند.</p>
      <h2>نصب و استفاده در وب</h2>
      <p>برای ۱۵ خانوادهٔ تازه و ارتقایافته، «نصب و وب» را بزن و فایل زیپ را باز کن. در ویندوز یا مک فایل TTF وزن دلخواه را باز کن و نصب را بزن. برنامهٔ طراحی را دوباره باز کن و نام انگلیسی قلم را با پیشوند Haji جست‌وجو کن.</p>
      <p>برای سایت، فایل WOFF2 را کنار فایل CSS بگذار. در نمونهٔ زیر نام فایل و وزن را مطابق بسته عوض کن.</p>
      <pre dir="ltr">@font-face {
  font-family: MyFont;
  src: url("face.woff2") format("woff2");
  font-weight: 700;
}
h1 {
  font-family: MyFont, sans-serif;
  font-weight: 700;
}</pre>
      <h2>قلم‌های تعاملی</h2>
      <p>با <a href="#studio/picture">قلم تصویرساز</a> واژه‌های <bdi>peak sun pine home</bdi> را به منظره یا ارقام را به نمودار تبدیل کن. برای دیدن نمونه‌های طراحی به <a href="#studio/inspiration">بانک الهام</a> برو.</p>
      <p>در <a href="#studio/markup">نشانه</a> عبارت **سلام** را بنویس و calt را خاموش و روشن کن. در <a href="#studio/maze">هزارتو</a> با فلش‌ها حرکت کن. برای بازی‌های دیگر، راهنمای <a href="#studio/arcade">آرکید</a> را باز کن.</p>
      <p>در <a href="#studio/hand">ساخت فونت دست‌خط</a> یک حرف لاتین یا رقم را بکش و نمونه‌های پیشنهادی را ببین. برای تغییر شکل‌های هندسی به <a href="#studio/doodle">تکمیل نقاشی</a> برو.</p>
      </section>`
    return () => {}
  }
  if (tab === "markup") {
    area.innerHTML = `<section class="work stack"><h2>حاجی نشانه</h2>
    <p>برای پررنگی دو ستاره، برای مورب یک ستاره و برای خط‌خوردگی دو مدک در دو طرف واژه بگذار. هر عبارت را در یک سطر و یک جهت بنویس.</p>
    <label>متن اصلی<textarea id="rawMD" rows="4" maxlength="260" dir="auto" spellcheck="false">**سلام**
*کتاب*
~~نمونه~~
**Bold**  *Italic*  ~~Strike~~</textarea></label>
    <label class="row"><input type="checkbox" id="caltMD" checked>نمایش نشانه‌گذاری با calt</label>
    <div id="mdView" dir="auto"></div>
    <div class="actions"><button data-act="install" data-id="Markup">دریافت TTF و WOFF2</button></div>
    <details open><summary>راهنمای نصب و محدودیت‌ها</summary><p>پس از باز کردن ZIP، فایل TTF را نصب و قلم Haji Markup را انتخاب کن. جایگزینی‌های زمینه‌ای را فعال کن. متن اصلی با نشانه‌ها کپی می‌شود. اگر نشانه‌ها روی صفحه ماندند، برنامه ممکن است calt را پشتیبانی نکند یا متن را به چند بخش بشکند.</p><p>هر قطعه حداکثر ۲۴ گلیف در یک مسیر شکل‌دهی دارد. قالب‌های تودرتو، ترکیب جهت‌ها، پیوندها و عنوان‌های Markdown در این نسخه پشتیبانی نمی‌شوند.</p></details></section>`
    const renderMD = () => {
      const view = $("mdView")
      // A new paragraph gives leading punctuation the script of its own line.
      // Delimiters remain literal, for the font to substitute during shaping.
      const lines = $("rawMD").value.split("\n")
      view.replaceChildren(
        ...lines.map((line, i) => {
          const run = document.createElement("bdi")
          run.dir = "auto"
          run.textContent = line + (i < lines.length - 1 ? "\n" : "")
          return run
        }),
      )
      view.style.fontFeatureSettings = '"calt" ' + Number($("caltMD").checked)
    }
    $("rawMD").oninput = $("caltMD").onchange = renderMD
    renderMD()
    return () => {}
  }
  if (tab === "maze") {
    area.innerHTML = `<section class="work stack" id="mazeGame">
    <p>دایره را به لوزی برسان تا دروازهٔ بالا سمت راست باز شود.</p>
    <div id="mazeBoard" dir="ltr" aria-label="صفحهٔ هزارتو">q</div>
    <div class="actions" dir="ltr">${[
      ["a", "←", "چپ"],
      ["w", "↑", "بالا"],
      ["s", "↓", "پایین"],
      ["d", "→", "راست"],
    ]
      .map(([key, title, desc]) => `<button aria-label="${desc}" data-step="${key}">${title}</button>`)
      .join("")}</div>
    <label>حرکت‌ها با کلیدهای WASD یا فلش‌ها<input id="track" dir="ltr" maxlength="48" autocomplete="off" spellcheck="false"></label>
    <output id="steps"></output><div class="actions"><button id="backStep">واگرد</button><button id="again">شروع دوباره</button><button data-act="install" data-id="Maze">دریافت فونت هزارتو</button></div>
    <small>برای بازی در برنامهٔ سازگار با OpenType، با قلم Haji Maze در خط انگلیسی q بنویس و فرمان‌ها را بدون فاصله ادامه بده. هر رشته تا ۴۸ حرکت دارد.</small></section>`
    const input = $("track")
    const sync = () => {
      input.value = input.value
        .toLowerCase()
        .replace(/[^wasd]/g, "")
        .slice(0, 48)
      $("mazeBoard").textContent = "q" + input.value
      $("backStep").disabled = !input.value
      $("steps").textContent = fa(input.value.length) + " از ۴۸ حرکت"
    }
    const play = (key) => {
      input.value += key
      sync()
    }
    area.querySelectorAll("[data-step]").forEach((b) => (b.onclick = () => play(b.dataset.step)))
    input.oninput = sync
    $("backStep").onclick = () => {
      input.value = input.value.slice(0, -1)
      sync()
    }
    $("again").onclick = () => {
      input.value = ""
      sync()
    }
    const keys = (e) => {
      if (e.ctrlKey || e.altKey || e.metaKey || e.isComposing) return
      const step =
        { ArrowUp: "w", ArrowDown: "s", ArrowLeft: "a", ArrowRight: "d" }[e.key] ||
        (e.target !== input && /^[wasd]$/i.test(e.key) ? e.key : "")
      if (step) {
        e.preventDefault()
        play(step)
      }
    }
    sync()
    document.addEventListener("keydown", keys)
    return () => document.removeEventListener("keydown", keys)
  }
  if (tab === "movie") {
    area.innerHTML = `<div class="studioGrid"><div class="work"><h2>از منحنی تا حرف</h2><p>پنج قلم فارسی در قاب عمودی. مسیر دور حروف با شکل‌دهی هرف‌باز و انیمیشن Manim ساخته شده است.</p><a download="Haji-Five.mp4" id="saveFilm">${icon("download")} دریافت MP4</a></div><video playsinline controls preload="metadata" aria-label="نمایش پنج قلم"></video></div>`
    $("saveFilm").href = area.querySelector("video").src = "data:video/mp4;base64,{{REEL}}"
    return () => area.querySelector("video").pause()
  }
  if (tab === "plain") {
    area.innerHTML = `<section class="work stack">
    <label>متن فارسی<textarea id="plainText" dir="auto" rows="5" maxlength="6000">در حال حاضر امکان دریافت قلم‌ها وجود دارد. به منظور مقایسه، دو قلم انتخاب کنید.</textarea></label>
    <p>روی عبارت زیرخط‌دار بزن تا جایگزین پیشنهادی را ببینی. این پیشنهادها از یک فهرست محلی می‌آیند و به بافت جمله وابسته‌اند.</p>
    <div id="plainProof" dir="auto"></div>
    <div class="actions" id="plainActions"><button id="shorten" class="primary"></button><button id="undoText">واگرد</button></div>
    <small id="plainCount" role="status"></small></section>`
    const field = $("plainText"),
      proof = $("plainProof"),
      undo = $("undoText"),
      shorten = $("shorten")
    const history = []
    const phrases = new Map([
      ["در حال حاضر", "اکنون"],
      ["به منظور", "برای"],
      ["به دلیل اینکه", "چون"],
      ["در صورتی که", "اگر"],
      ["در رابطه با", "دربارهٔ"],
      ["در خصوص", "دربارهٔ"],
      ["از طریق", "از راه"],
      ["به صورت روزانه", "هر روز"],
      ["به عنوان مثال", "مثلاً"],
      ["با توجه به اینکه", "چون"],
      ["به عبارت دیگر", "یعنی"],
      ["قادر است", "می‌تواند"],
      ["می باشد", "است"],
      ["می باشند", "هستند"],
      ["در اسرع وقت", "هرچه زودتر"],
      ["در راستای", "برای"],
      ["این امکان را دارد", "می‌تواند"],
      ["برخوردار است", "بهره دارد"],
      ["به صورت رایگان", "رایگان"],
      ["لازم به ذکر است که", "گفتنی است"],
    ])
    const norm = (s) =>
      s
        .replace(/ي/g, "ی")
        .replace(/ك/g, "ک")
        .replace(/[\u200c\t]/g, " ")
    const re = new RegExp(
      "(?<![\\p{L}\\p{M}])(" + [...phrases.keys()].join("|") + ")(?![\\p{L}\\p{M}])",
      "gu",
    )
    function review() {
      const value = field.value
      proof.replaceChildren()
      let end = 0,
        total = 0,
        selected
      shorten.hidden = true
      undo.disabled = !history.length
      for (const m of norm(value).matchAll(re)) {
        const start = m.index,
          stop = start + m[0].length,
          word = phrases.get(m[0])
        const button = document.createElement("button")
        button.textContent = value.slice(start, stop)
        button.setAttribute("aria-pressed", "false")
        button.onclick = () => {
          selected?.setAttribute("aria-pressed", "false")
          selected = button
          selected.setAttribute("aria-pressed", "true")
          shorten.hidden = false
          shorten.textContent = "جایگزینی با «" + word + "»"
          shorten.onclick = () => {
            history.push(value)
            field.setRangeText(word, start, stop, "end")
            review()
          }
        }
        proof.append(value.slice(end, start), button)
        end = stop
        total++
      }
      proof.append(value.slice(end))
      $("plainCount").textContent = total ? fa(total) + " پیشنهاد برای بررسی" : "عبارتی از فهرست پیدا نشد."
    }
    field.oninput = () => {
      history.length = 0
      review()
    }
    undo.onclick = () => {
      if (history.length) {
        field.value = history.pop()
        review()
      }
    }
    review()
    return () => {}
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
    if (tab === "arcade")
      area.insertAdjacentHTML(
        "afterbegin",
        `<div class="actions"><button data-act="install" data-id="Arcade">دریافت فونت سه‌بازی آرکید</button><a href="#studio/maze">هزارتو</a></div>`,
      )
    if (tab === "arcade")
      area.insertAdjacentHTML(
        "afterbegin",
        `<details class="panel"><summary>راهنمای فونت آرکید</summary><p>TTF را نصب و Haji Arcade را در متن انگلیسی انتخاب کن. در خطی تازه snake برای مار، sokoban برای جعبه یا guess برای حدس واژه بنویس. با کلیدهای w a s d حرکت کن یا بعد از guess یک کلمهٔ انگلیسی پنج‌حرفی بنویس. برای واگرد، آخرین حرف را حذف کن. ده بازی دیگر فقط در مرورگر اجرا می‌شوند.</p></details>`,
      )
    if (tab === "archive")
      area.insertAdjacentHTML(
        "afterbegin",
        `<div class="actions"><a href="#studio/inspiration">بانک الهام و نمونه‌های زنده</a></div>`,
      )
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
    if (tab === "maker") {
      const additions = desk.items
        .filter((f) => !f.id.startsWith("Atlas"))
        .map((f) => ({
          id: "Desk" + f.id,
          label: f.name + " · کارگاه",
          usage: f.tag,
          files: f.files,
          next: true,
        }))
      const payload = Object.fromEntries(
        additions.flatMap((f) => Object.values(f.files).map((n) => [n, library.files[n]])),
      )
      const f = desk.selected
      const select = f
        ? `chooseFace(${JSON.stringify(f.id.startsWith("Atlas") ? f.id : "Desk" + f.id)},${desk.heavy(f)});document.getElementById("copy").value=${JSON.stringify(f.sample)};setSmart(true);update();`
        : ""
      const boot = ".then(boot).then(()=>startLab())"
      source = source.replace(
        boot,
        () =>
          boot +
          `.then(()=>{
        Object.assign(nextPayload,${JSON.stringify(payload)})
        for(const face of ${JSON.stringify(additions)}){
          families.push(face)
          document.getElementById("face").add(new Option(face.label,face.id))
        }
        ${select}
        window.scrollTo(0,document.getElementById("studio").getBoundingClientRect().top+scrollY)
      })`,
      )
    }
    function syncTheme() {
      const doc = frame.contentDocument
      if (!doc) return
      const mode = desk.state.dark ? "dark" : "light"
      doc.documentElement.dataset.desk = mode
      const palette = getComputedStyle(document.documentElement)
      for (const key of ["surface", "paper", "text", "line", "mute", "accent", "selected", "brand"])
        doc.documentElement.style.setProperty("--desk-" + key, palette.getPropertyValue("--" + key))
      const night = doc.getElementById("night")
      if (night) {
        night.setAttribute("aria-checked", String(desk.state.dark))
        doc.getElementById("comparison")?.classList.toggle("night", desk.state.dark)
      }
      frame.contentWindow.dispatchEvent(new Event("desk-theme"))
    }
    frame.onload = syncTheme
    window.addEventListener("desk-theme", syncTheme)
    frame.srcdoc = source.replace("<html ", `<html data-desk="${desk.state.dark ? "dark" : "light"}" `)
    $("portable").onclick = () => save(new Blob([html], { type: "text/html" }), "Haji-" + id + ".html")
    return () => {
      window.removeEventListener("desk-theme", syncTheme)
      frame.onload = null
      frame.remove()
    }
  }
  area.innerHTML = `<div class="studioGrid"><section class="work stack"><h2>متن دست‌نویس</h2><p>در بخش «سبک خودت» یک نویسه بکش، «یافتن سبک» را بزن و فونت TTF را بگیر. فایل را نصب کن و نام Haji Ink را در فهرست قلم‌ها پیدا کن. نمونه‌های رسم‌شده با خروج از این صفحه پاک می‌شوند.</p>
 <canvas id="written" width="1400" height="420" aria-label="خروجی دست‌خط لاتین"></canvas>
 <label>حروف و ارقام انگلیسی<input id="handText" dir="ltr" maxlength="36" value="Haji Font 2026"></label>
 <div class="actions"><button id="roll">${icon("shuffle")} سبک دیگر</button><button id="trace">${icon("play")} حرکت قلم</button><button id="makeInk" class="primary">${icon("download")} فونت TTF</button><button id="handSave">${icon("download")} PNG</button></div>
 <output id="handState"></output><small>این مدل کوچک برای لاتین آموزش دیده است. متن فارسی را در بخش پوستر و ویدیو بساز.</small></section>
 <section class="work stack"><h2>سبک خودت را امتحان کن</h2>
 <label>همین نویسه را در کادر بنویس<input dir="ltr" id="letter" value="4" maxlength="1"></label>
 <canvas id="hint" width="500" height="320" aria-label="محل کشیدن نویسه با لمس، قلم یا ماوس"></canvas>
 <div class="actions"><button id="fitHand" class="primary">${icon("sparkles")} یافتن سبک</button><button id="rub">${icon("eraser")} پاک کردن</button></div>
 <output id="savedSigns"></output><button id="clearSigns" hidden>حذف حروف شخصی</button><small>پس از یافتن سبک، همین نویسه در فونت می‌ماند. برای جایگزینی حروف دیگر، کادر را پاک کن و حرف بعدی را بکش. خروجی آزمایشی شامل ۵۲ حرف لاتین، ۱۰ رقم و فاصله است. شباهت تصویر با ۱۲۸ نمونه روی همین دستگاه سنجیده می‌شود. نتیجه تقریبی است و مدل دوباره آموزش نمی‌بیند.</small></section></div>`
  const samples = new Map()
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
    strokes = valid ? HandFont.line(field.value, seed, samples) : []
    $("savedSigns").textContent = samples.size ? "حروف شخصی · " + [...samples.keys()].join(" ") : ""
    $("clearSigns").hidden = !samples.size
    $("makeInk").disabled = !valid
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
  $("clearSigns").onclick = () => {
    job++
    samples.clear()
    render()
  }
  $("makeInk").onclick = async () => {
    job++
    const b = $("makeInk")
    b.disabled = true
    try {
      const { out, name } = HandFont.build(seed, samples)
      await new FontFace(name, out).load()
      save(new Blob([out], { type: "font/ttf" }), name + ".ttf")
      msg.textContent = "فونت ساخته شد · " + name
    } catch {
      toast("ساخت فونت انجام نشد. یک سبک دیگر را امتحان کن.")
    } finally {
      b.disabled = false
    }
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
    samples.set(ch, HandFont.trace(paths, ch))
    seed = choice
    render(true)
  }
  render()
  return () => {
    job++
    cancelAnimationFrame(raf)
  }
}
