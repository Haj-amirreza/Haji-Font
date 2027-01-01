const DeskDesign = (() => {
  const { fa, normalize: esc } = DeskModel
  const $ = (id) => document.getElementById(id)
  const icon = (n) => `<svg class="glyph" aria-hidden="true"><use href="#i-${n}"/></svg>`
  const colors = ["#3156ee", "#7950df", "#ce393f", "#00769b", "#a55500", "#087e61"]
  function restore(r) {
    return {
      mode: ["light", "dark", "system"].includes(r?.mode) ? r.mode : "light",
      color: colors.includes(r?.color) ? r.color : colors[0],
      size: [16, 18, 20, 23, 26].includes(r?.size) ? r.size : 18,
      face: ["Kadr", "Rava", "Pocket"].includes(r?.face) ? r.face : "Rava",
      justify: !!r?.justify,
      bold: !!r?.bold,
    }
  }
  function apply(state) {
    const r = state.reader
    state.dark = r.mode === "system" ? matchMedia("(prefers-color-scheme: dark)").matches : r.mode === "dark"
    document.documentElement.style.setProperty("--brand", r.color)
  }
  function nav(page) {
    for (const a of document.querySelectorAll("#menu>a"))
      if (a.hash === "#" + page) a.setAttribute("aria-current", "page")
      else a.removeAttribute("aria-current")
    const dest =
      page === "saved"
        ? "saved"
        : page === "explore"
          ? "explore"
          : ["studio", "compare", "lab", "reader", "controls"].includes(page)
            ? "studio"
            : "home"
    for (const a of $("dock").children)
      if (a.hash === "#" + dest) a.setAttribute("aria-current", "page")
      else a.removeAttribute("aria-current")
    $("dock").style.setProperty("--position", ["home", "explore", "studio", "saved"].indexOf(dest))
    document.body.dataset.page = page
    $("content")
      .getAnimations()
      .forEach((a) => a.cancel())
    if (
      !matchMedia("(prefers-reduced-motion: reduce)").matches &&
      !document.documentElement.classList.contains("quiet")
    )
      $("content").animate(
        [
          { opacity: 0.55, transform: "translateY(7px)" },
          { opacity: 1, transform: "none" },
        ],
        { duration: 225, easing: "ease-out" },
      )
  }
  function ring(items) {
    const groups = [
      ["تیتر و پوستر", "#4c65f8", ["تیتر", "ریلز", "پوستر", "نشان"]],
      ["متن و رابط", "#12ae89", ["متن", "سند", "رابط", "زیرنویس"]],
      ["بازی و موشن", "#ffa830", ["بازی", "موشن"]],
      ["سایر", "#ac92ed", []],
    ]
    const data = groups.map(([name, color]) => ({ name, color, n: 0 }))
    for (const f of items) (data[groups.findIndex((g) => g[2].includes(f.tag))] || data[3]).n++
    let start = 0
    const paths = data
      .map(({ color, n }) => {
        const len = (n / items.length) * 100
        const s = `<g transform="rotate(${start * 3.6 - 90} 100 100)" stroke="${color}"><circle cx="100" cy="100" r="87" stroke-width="5" pathLength="100" stroke-dasharray="${len - 1.6} 100"/><circle cx="100" cy="100" r="73" opacity=".22" stroke-width="15" pathLength="100" stroke-dasharray="${len - 4} 100" transform="rotate(4 100 100)"/></g>`
        start += len
        return s
      })
      .join("")
    return `<article class="stats"><div class="row"><h2>کتابخانهٔ من</h2><a class="orbLink" href="#fonts" aria-label="همهٔ قلم‌ها">${icon("arrow-up-left")}</a></div>
 <div class="statBody"><div class="donut"><svg viewBox="0 0 200 200" stroke-linecap="round" fill="none" aria-hidden="true">${paths}</svg><b>${fa(items.length)}<small>خانواده</small></b></div>
 <ul>${data.map((d) => `<li><i style="background:${d.color}"></i>${d.name}<b>${fa(d.n)}</b></li>`).join("")}</ul></div></article>`
  }
  function home({ root, items, get, active, sample, heavy, favorites, cuts, label }) {
    const top = active().slice(0, 5),
      f = top[0] || items[0]
    root.innerHTML = `<div class="featureRow"><section class="spot">
 {{NIB}}<div class="spotCopy"><b>${icon("sparkles")} انتخاب کارگاه</b>
 <h1 data-font="${f.files[heavy(f)]}">حاجی ${esc(f.name)}</h1>
 <p>${f.id === "Boresh" ? "تیترهای درشت برای ریلز و پوستر" : esc(f.tag)}</p>
 <a href="#font/${f.id}">مشاهدهٔ قلم ${icon("arrow-left")}</a></div></section>
 ${ring(items)}</div>
 <div class="row headrow"><h2>پنج قلم برتر</h2><a href="#fonts">همهٔ قلم‌ها ${icon("chevron-left")}</a></div>
 <div class="featured">${top
   .map(
     (
       f,
       i,
     ) => `<article style="--delay:${i * 40}ms;--tint:${["#ddd9ff", "#f6e8ca", "#d7edff", "#ffc6aa", "#bdf659"][i]}">
 <a href="#font/${f.id}"><span dir="ltr">0${i + 1}</span>${sample(f.files[heavy(f)], f.name, "bigName")}<small>${esc(f.tag)} <b>${icon("arrow-up-left")}</b></small></a>${favorites(f)}</article>`,
   )
   .join("")}</div>
 <div class="row headrow"><h2>اکسپلور قالب‌ها</h2><a href="#explore">مشاهدهٔ همه ${icon("chevron-left")}</a></div>
 <div class="launchers">${scenes
   .slice(0, 3)
   .map(
     (s, i) =>
       `<a href="#explore/${s[0]}"><span class="scene ${s[0]}">${back(s[0])}<span class="live" data-font="${get(s[3]).files[s[4]]}">${esc(s[5])}</span></span><b>${icon(s[2])} ${s[1]} ${icon("arrow-up-left")}</b></a>`,
   )
   .join("")}</div>
 <div class="row headrow"><h2>بسته‌های منتخب</h2><div class="packActions"><button class="installPack" data-act="install">${icon("download")} نصب ۵ برتر · TTF</button><button data-act="top" data-id="5">نسخهٔ وب · WOFF2</button></div></div><div class="tags levels">${cuts.map((n) => `<a href="#top/${n}">${label(n)}</a>`).join("")}</div>
 <div class="row headrow"><h2>ابزارهای نوشتن</h2></div>${tools()}`
  }
  function tools() {
    return `<div class="launch">${[
      ["studio/hand", "signature", "دست‌خط"],
      ["studio/type", "keyboard", "اصلاح تایپ"],
      ["studio/movie", "film", "حرکت قلم"],
      ["reader", "book-open", "حالت مطالعه"],
      ["compare", "columns-2", "مقایسه"],
      ["lab", "flask-conical", "آزمایشگاه"],
    ]
      .map(([href, i, t]) => `<a href="#${href}">${icon(i)}${t}</a>`)
      .join("")}</div>`
  }
  const scenes = [
    ["code", "کدنویسی", "square-terminal", "Code", 500, "const score = 128;"],
    ["game", "بازی", "gamepad-2", "Pixel", 700, "مرحلهٔ اول"],
    ["quest", "زیرنویس بازی", "monitor-play", "Rava", 700, "از پل رد شو، عجله کن!"],
    ["poster", "پوستر", "image", "Zarb", 900, "اتفاق بزرگ"],
    [
      "paper",
      "کتاب و اسناد",
      "book-open",
      "Rava",
      400,
      "صبح، نور از لابه‌لای پرده گذشت. دفتر را باز کردم و اولین سطرِ قصه را نوشتم.",
    ],
    ["short", "ریلز و کاور", "clapperboard", "Boresh", 900, "وقتِ شروعه!"],
    ["phone", "رابط موبایل", "smartphone", "Pocket", 500, "پیام جدیدی دارید"],
    ["movie", "زیرنویس فیلم", "film", "Rava", 600, "اینجا بود که همدیگر را دیدیم."],
    ["motion", "موشن‌تکست", "play", "Moj", 700, "هم‌موج شو"],
    ["lesson", "جزوه و آموزش", "graduation-cap", "Kadr", 600, "نمودار پیشرفت دوره"],
    ["web", "وب و داشبورد", "panels-top-left", "Kadr", 500, "گزارش این هفته"],
  ]
  function back(k) {
    if (k === "game")
      return `<span class="scoreline">♥ ♥ ♥ 　+۱۲۰</span><svg class="pixelField" viewBox="0 0 320 100" aria-hidden="true" shape-rendering="crispEdges"><path fill="#172944" d="M0 50h20V32h25V12h20v20h20v18h18v20h110V48h22V25h20V5h20v20h22v25h23v50H0z"/><path fill="#090f22" d="M0 73h320v27H0z"/><path fill="#bcfa54" d="M0 73h320v5H0zM125 71v-17h7V44h17v10h6v17h-9v-6h-12v6z"/><path stroke="#ffd04d" stroke-width="8" d="M187 40v12m20-23v12m20-1v12"/></svg>`
    if (k === "quest" || k === "movie")
      return `<svg class="land" viewBox="0 0 480 240" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><circle cx="267" cy="90" r="34" fill="#ffefc0"/><path fill="#383c4e" opacity=".62" d="M0 80L100 35l75 60 39-12 70 35 65-42 21 9 110-53v220H0Z"/><path fill="#191f31" d="M0 23l70 55 74 35 62 57 59-18 50-10 77-46 88-26v176H0Z"/><path fill="#0c1222" d="M0 90l90 50 100 28 107-1 75-30 108-28v150H0Z"/><path fill="#0c1222" d="M225 172l9-38h11l9 38Z"/><circle cx="240" cy="129" r="6" fill="#0c1222"/></svg>${k === "quest" ? '<span class="scoreline">◇ ایستگاه شمالی</span>' : ""}`
    if (k === "code")
      return '<span class="editorTop" dir="ltr">●　●　●　　 main.js</span><span class="source" dir="ltr"><i>01</i> function nextLevel() {<br><i>02</i><br><i>03</i>　 return score + 1;<br><i>04</i> }</span>'
    if (k === "lesson" || k === "web")
      return '<span class="bars"><i></i><i></i><i></i><i></i><i></i><i></i></span>'
    if (k === "phone") return '<span class="device">۹:۴۱　　　　　　　 ● ● ●<br> <br>پیام‌ها</span>'
    if (k === "paper") return '<span class="pageNo">فصل یک　 /　 ۱۲</span>'
    return `<span class="sign">HAJI　/　${k.toUpperCase()}</span>`
  }
  // Drafts stay in memory while switching tabs and are never saved to storage.
  const drafts = new Map()
  function explore({ root, get, active, favorites, font, heavy }, selected) {
    const order = [...scenes].sort((a, b) => Number(b[0] === selected) - Number(a[0] === selected))
    root.innerHTML = `<div class="row"><h1>اکسپلور قالب‌ها</h1><a href="#compare">${icon("columns-2")} مقایسه</a></div>
 <nav class="jump">${scenes.map(([id, n]) => `<button data-jump="${id}">${n}</button>`).join("")}</nav><div class="sceneGrid"></div>`
    const grid = root.querySelector(".sceneGrid")
    for (const [id, title, i, fid, w, text] of order) {
      const panel = document.createElement("article")
      panel.className = "work"
      panel.id = "view-" + id
      const draft = drafts.get(id)
      const list = active(),
        initial = list.find((f) => f.id === (draft?.family || fid)) || list[0] || get(fid)
      if (!list.length) list.push(initial)
      panel.innerHTML = `<div class="row"><h2>${icon(i)} ${title}</h2><div class="mark"></div></div><div class="scene ${id}" aria-label="پیش‌نمایش ${title}">${back(id)}<div data-managed class="live" dir="auto"></div></div>
 <input aria-label="متن ${title}" maxlength="${id === "paper" ? 140 : 60}" dir="auto">
 <div class="selectors"><select aria-label="قلم ${title}">${list.map((f) => `<option value="${f.id}">${esc(f.name)}</option>`).join("")}</select><select aria-label="وزن ${title}"></select><a aria-label="مشاهدهٔ قلم ${title}">${icon("arrow-up-left")}</a></div>`
      grid.append(panel)
      const [family, weight] = panel.querySelectorAll("select"),
        field = panel.querySelector("input"),
        preview = panel.querySelector(".live")
      family.value = initial.id
      field.value = draft?.text ?? text
      function fit() {
        preview.textContent = field.value
        preview.style.fontSize = ""
        let size = parseFloat(getComputedStyle(preview).fontSize)
        while (
          (preview.scrollWidth > preview.clientWidth + 1 ||
            preview.scrollHeight > preview.clientHeight + 1) &&
          size > 11
        )
          preview.style.fontSize = (size -= 1) + "px"
      }
      function set() {
        const f = get(family.value),
          name = f.files[weight.value]
        preview.dataset.font = name
        font(name)
          .then((face) => {
            if (preview.dataset.font === name) {
              preview.style.fontFamily = face
              fit()
            }
          })
          .catch(() => (preview.textContent = "خطای بارگذاری"))
      }
      function change() {
        const f = get(family.value)
        weight.replaceChildren(...Object.keys(f.files).map((n) => new Option("وزن " + fa(n), n)))
        const preferred = draft?.family === f.id ? draft.weight : w
        weight.value = String(f.files[preferred] ? preferred : heavy(f))
        panel.querySelector(".mark").innerHTML = favorites(f)
        panel.querySelector("a").href = "#font/" + f.id
        set()
      }
      family.onchange = change
      weight.onchange = set
      field.oninput = fit
      change()
      panel.fit = fit
      panel.remember = () => drafts.set(id, { text: field.value, family: family.value, weight: weight.value })
    }
    for (const b of root.querySelectorAll("[data-jump]"))
      b.onclick = () => {
        const panel = $("view-" + b.dataset.jump)
        panel.scrollIntoView({
          block: "center",
          behavior:
            matchMedia("(prefers-reduced-motion: reduce)").matches ||
            document.documentElement.classList.contains("quiet")
              ? "instant"
              : "smooth",
        })
        panel.querySelector("input").focus({ preventScroll: true })
      }
    const resize = new ResizeObserver(() => {
      for (const panel of grid.children) panel.fit()
    })
    resize.observe(grid)
    return () => {
      resize.disconnect()
      for (const panel of grid.children) panel.remember()
    }
  }
  function reader({ root, state, theme, persist, get, font }) {
    const r = state.reader
    root.innerHTML = `<div class="row"><h1>ظاهر و مطالعه</h1><a href="#controls">${icon("settings")} تنظیم حرکت</a></div><div class="reading">
 <section class="work"><h2>نمونهٔ متن</h2><div id="reading" role="textbox" aria-label="متن مطالعه" contenteditable="plaintext-only">در کوچه‌های قدیمی شهر، صدای آرام باران می‌آمد. پنجره را باز کردم. بوی خاکِ نم‌خورده در اتاق پیچید و چراغ‌ها یکی‌یکی روشن شدند. ساعت ۰۷:۴۸ بود.</div></section>
 <div class="work stack"><h2>نمای برنامه</h2><div class="modes">${[
   ["system", "سیستم"],
   ["light", "روشن"],
   ["dark", "تیره"],
 ]
   .map(([k, t]) => `<button data-mode="${k}"><i></i>${t}</button>`)
   .join("")}</div>
 <div class="swatches">${colors.map((c, i) => `<button data-color="${c}" style="--ink:${c}" aria-label="${["آبی", "بنفش", "قرمز", "فیروزه‌ای", "نارنجی", "سبز"][i]}">${icon("check")}</button>`).join("")}</div>
 <label>قلم مطالعه<select id="readfont">${["Rava", "Kadr", "Pocket"].map((id) => `<option value="${id}">${esc(get(id).name)}</option>`).join("")}</select></label>
 <label>اندازهٔ متن <output id="pt"></output><input id="readsize" type="range" min="0" max="4"></label><div class="row"><button id="strong">ضخیم</button><button id="justify">تراز دوطرفه</button></div></div></div>`
    const sizes = [16, 18, 20, 23, 26]
    function show(write = true) {
      theme()
      if (write) persist()
      for (const b of root.querySelectorAll("[data-mode],[data-color]")) {
        const k = b.dataset.mode ? "mode" : "color"
        b.setAttribute("aria-pressed", r[k] === b.dataset[k])
        b.onclick = () => {
          r[k] = b.dataset[k]
          show()
        }
      }
      for (const [id, k] of [
        ["strong", "bold"],
        ["justify", "justify"],
      ]) {
        $(id).setAttribute("aria-pressed", r[k])
        $(id).onclick = () => {
          r[k] = !r[k]
          show()
        }
      }
      $("readfont").value = r.face
      $("readsize").value = sizes.indexOf(r.size)
      $("pt").textContent = fa(r.size)
      const s = $("reading").style
      s.fontSize = r.size + "px"
      s.textAlign = r.justify ? "justify" : "right"
      const file = get(r.face).files[r.bold ? 700 : 400]
      font(file).then((f) => {
        if (file === get(r.face).files[r.bold ? 700 : 400]) s.fontFamily = f
      })
    }
    $("readfont").onchange = (e) => {
      r.face = e.target.value
      show()
    }
    $("readsize").oninput = (e) => {
      r.size = sizes[e.target.value]
      show()
    }
    show(false)
  }
  return { icon, home, explore, reader, restore, apply, nav, tools }
})()
