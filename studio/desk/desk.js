;(() => {
  "use strict"
  const { items, files, hashes, notices } = library
  const { fa, key, normalize: esc, filter, archive } = DeskModel
  const $ = (id) => document.getElementById(id),
    root = $("content"),
    body = document.documentElement
  const get = (id) => items.find((f) => f.id === id)
  const tags = [...new Set(items.map((f) => f.tag))]
  const groups = [...new Set(items.map((f) => f.base))]
  const views = new Map(),
    storage = "haji-desk-v1"
  let state = { saved: [], cart: [], hidden: [], notes: {}, nick: "", effects: true }
  try {
    const stored = JSON.parse(localStorage.getItem(storage))
    if (stored) {
      for (const k of ["saved", "cart", "hidden"])
        if (Array.isArray(stored[k])) state[k] = [...new Set(stored[k].filter(get))]
      for (const f of items)
        if (typeof stored.notes?.[f.id] === "string") state.notes[f.id] = stored.notes[f.id].slice(0, 600)
      state.nick = String(stored.nick || "").slice(0, 40)
      state.inkTheme = !!stored.inkTheme
      state.effects = stored.effects !== false
      state.dark = !!stored.dark
      state.reader = DeskDesign.restore(stored.reader)
    }
  } catch {
    /* Browser policy may disallow persistence for file URLs. */
  }
  function persist() {
    $("qty").textContent = fa(state.cart.length)
    try {
      localStorage.setItem(storage, JSON.stringify(state))
      return true
    } catch {
      return false
    }
  }
  const bytes = (name) => Uint8Array.from(atob(files[name]), (c) => c.charCodeAt(0))
  function font(name) {
    if (!views.has(name)) {
      const font = new FontFace("HF" + views.size, bytes(name))
      views.set(
        name,
        font.load().then((f) => {
          document.fonts.add(f)
          return f.family
        }),
      )
    }
    return views.get(name)
  }
  const watch = new IntersectionObserver(
    (entries) =>
      entries.forEach((e) => {
        if (!e.isIntersecting) return
        const x = e.target
        watch.unobserve(x)
        font(x.dataset.font)
          .then((name) => {
            x.style.fontFamily = name
            if (x.matches(".bigName") && x.scrollWidth > x.clientWidth && x.clientWidth)
              x.style.fontSize =
                Math.floor(
                  (((89 * x.clientWidth) / x.scrollWidth) * parseFloat(getComputedStyle(x).fontSize)) /
                    x.closest("article").clientWidth,
                ) + "cqw"
          })
          .catch(() => toast("این وزن در مرورگر بارگذاری نشد."))
      }),
    { rootMargin: "200px" },
  )
  function load(el = root) {
    el.querySelectorAll("[data-font]:not(.live[data-managed])").forEach((x) => watch.observe(x))
  }
  const weights = (f) => Object.keys(f.files)
  const heavy = (f) => weights(f).at(-1)
  const option = (v, t = v, current = "") =>
    '<option value="' + esc(v) + '" ' + (v === current ? "selected" : "") + ">" + esc(t) + "</option>"
  const choices = (list, current) => list.map((v) => option(v, v, current)).join("")
  const link = (route, title, cl = "") => '<a class="' + cl + '" href="#' + route + '">' + esc(title) + "</a>"
  const action = (a, id, title, cl = "", extra = "") =>
    '<button class="' +
    cl +
    '" data-act="' +
    a +
    '" data-id="' +
    id +
    '" ' +
    extra +
    ">" +
    esc(title) +
    "</button>"
  const sample = (name, s, cl = "sample", size = 0) =>
    '<div dir="auto" class="' +
    cl +
    '" data-font="' +
    name +
    '" ' +
    (size ? 'style="font-size:' + size + 'px"' : "") +
    ">" +
    esc(s) +
    "</div>"
  let timer,
    reverse,
    slide = 0,
    cleanup = () => {},
    refresh = () => {},
    filterState = { s: "", tag: "", base: "", order: "default", size: 36 },
    example = ""
  function toast(msg, undo) {
    clearTimeout(timer)
    reverse = undo
    $("undo").hidden = !undo
    $("notice").textContent = msg
    $("toast").hidden = false
    if (!undo) timer = setTimeout(() => ($("toast").hidden = true), 3600)
  }
  $("dismiss").onclick = () => {
    $("toast").hidden = true
    reverse = null
  }
  $("undo").onclick = () => {
    const fn = reverse
    $("dismiss").click()
    fn?.()
  }
  function modal(title, html) {
    $("modalName").textContent = title
    $("modalBody").innerHTML = html
    load($("modalBody"))
    $("dialog").showModal()
  }
  function save(blob, filename) {
    const a = document.createElement("a")
    a.download = filename
    a.href = URL.createObjectURL(blob)
    a.click()
    setTimeout(() => URL.revokeObjectURL(a.href), 30000)
  }
  function download(list) {
    const entries = new Map()
    for (const f of list) {
      for (const path of Object.values(f.files)) entries.set(f.id + "/" + path, bytes(path))
      entries.set(f.id + "/LICENSES.txt", f.license.map((k) => notices[k]).join("\n\n"))
    }
    save(archive(entries), "Haji-" + (list.length === 1 ? list[0].id : "Collection") + ".zip")
  }
  function theme() {
    DeskDesign.apply(state)
    body.classList.toggle("dark", !!state.dark)
    $("theme").innerHTML = DeskDesign.icon(state.dark ? "sun" : "moon")
    $("theme").setAttribute("aria-pressed", !!state.dark)
    body.classList.toggle("quiet", !state.effects)
  }
  $("theme").onclick = () =>
    InkTheme(state, $("theme"), () => {
      state.reader.mode = state.dark ? "light" : "dark"
      theme()
      persist()
      window.dispatchEvent(new Event("desk-theme"))
    })
  const favorites = (f) =>
    action(
      "saved",
      f.id,
      "",
      "icon",
      'aria-label="علاقه‌مندی ' + esc(f.name) + '" aria-pressed="' + state.saved.includes(f.id) + '"',
    ).replace("</button>", DeskDesign.icon("heart") + "</button>")
  const cart = (f) =>
    action(
      "cart",
      f.id,
      state.cart.includes(f.id) ? "حذف از سبد" : "افزودن به سبد",
      "",
      'aria-pressed="' + state.cart.includes(f.id) + '"',
    )
  function poster(f, custom = "", size = 0) {
    const file = f.files[heavy(f)]
    return `<div class="poster" style="background:#${f.paper};color:#${f.ink}">
    ${sample(file, f.name, "posterName")}${sample(file, custom || f.sample, "artText", size)}</div>`
  }
  function card(f, custom = "", size = 0) {
    return `<article class="card" data-row="${f.id}"><a href="#font/${f.id}" aria-label="مشاهدهٔ ${esc(f.name)}">
    ${poster(f, custom, size)}</a><div class="pad"><div class="row">${cart(f)}${favorites(f)}</div></div></article>`
  }
  const active = () => items.filter((f) => !state.hidden.includes(f.id))
  const section = (t, more = "") => '<div class="row section"><h2>' + esc(t) + "</h2>" + more + "</div>"
  const allTags = () =>
    '<div class="tags">' +
    tags.map((t) => link("tag/" + t, t + "  ·  " + fa(active().filter((f) => f.tag === t).length))).join("") +
    "</div>"
  function home() {
    const list = ["Boresh", "Rava", "Kadr", "Zarb", "Pixel", "Pocket", "Moj"]
      .map(get)
      .filter((f) => !state.hidden.includes(f.id))
    const f = list[slide % list.length] || active()[0]
    if (!f) {
      root.innerHTML = link("admin", "نمایش دوبارهٔ خانواده‌ها در مدیریت")
      return
    }
    root.innerHTML =
      '<section class="hero">' +
      poster(f) +
      '<div class="info"><small>منتخب کارگاه &nbsp; / &nbsp; ' +
      esc(f.tag) +
      "</small><h1>حاجی " +
      esc(f.name) +
      "</h1><p>" +
      esc(f.note) +
      '</p><div class="meta">' +
      fa(weights(f).length) +
      ' وزن · دریافت رایگان</div><div class="row">' +
      link("font/" + f.id, "مشاهده و دریافت", "primary") +
      favorites(f) +
      '</div><div class="row">' +
      action("prev", "", "→", "", 'aria-label="قلم قبلی"') +
      action("next", "", "←", "", 'aria-label="قلم بعدی"') +
      link("fonts", "همهٔ قلم‌ها") +
      "</div></div></section>" +
      ranking() +
      section("بر اساس کاربرد", link("lab", "تست با متن خودت")) +
      allTags() +
      section("تازه‌های کارگاه", link("fonts", "مشاهدهٔ همه")) +
      '<div class="grid">' +
      active()
        .slice(0, 6)
        .map((f) => card(f))
        .join("") +
      "</div>" +
      section("راهنمای کارگاه") +
      faq(2)
  }
  function catalog(tag) {
    if (tag !== undefined)
      filterState = { ...filterState, tag: tags.includes(tag) ? tag : "", s: "", base: "" }
    const s = filterState
    root.innerHTML =
      '<h1>کتابخانهٔ فونت</h1><div class="cols section"><form class="panel" id="filters"><h2>فیلترها</h2><label>جست‌وجو<input id="query" type="search" value="' +
      esc(s.s) +
      '" placeholder="نام، وزن یا سبک"></label><label>کاربرد<select id="usage">' +
      option("", "همه") +
      choices(tags, s.tag) +
      '</select></label><label>پایهٔ طراحی<select id="source">' +
      option("", "همه") +
      choices(groups, s.base) +
      '</select></label><label>مرتب‌سازی<select id="order">' +
      option("default", "پیشنهاد کارگاه", s.order) +
      option("abc", "الفبایی", s.order) +
      option("weight", "سنگین‌ترین", s.order) +
      '</select></label><label>اندازه <output id="fs"></output><input id="scale" type="range" min="14" max="72" value="' +
      s.size +
      '"></label><button type="button" id="reset">بازنشانی</button></form><div class="stack"><input id="example" aria-label="متن همهٔ کارت‌ها" placeholder="متن دلخواه برای همهٔ قلم‌ها" maxlength="70" value="' +
      esc(example) +
      '"><strong id="total" role="status"></strong><div id="results" class="grid"></div><button id="more">نمایش بیشتر</button></div></div>'
    let limit = 12
    function draw() {
      let list = filter(active(), s.s, s.tag, s.base)
      if (list.some((f) => key(f.name) === key(s.s))) list = list.filter((f) => key(f.name) === key(s.s))
      if (s.order === "abc") list.sort((a, b) => a.name.localeCompare(b.name, "fa"))
      if (s.order === "weight") list.sort((a, b) => heavy(b) - heavy(a))
      $("total").textContent = list.length
        ? fa(list.length) + " خانواده"
        : "موردی پیدا نشد. فیلترها را تغییر دهید."
      $("fs").textContent = fa(s.size) + " پیکسل"
      watch.disconnect()
      $("results").innerHTML = list
        .slice(0, limit)
        .map((f) => card(f, example, s.size))
        .join("")
      $("more").hidden = list.length <= limit
      load()
    }
    $("filters").onsubmit = (e) => e.preventDefault()
    for (const [id, k] of [
      ["query", "s"],
      ["usage", "tag"],
      ["source", "base"],
      ["order", "order"],
    ])
      $(id).oninput = (e) => {
        s[k] = e.target.value
        limit = 12
        draw()
      }
    $("scale").oninput = (e) => {
      s.size = +e.target.value
      $("fs").textContent = fa(s.size) + " پیکسل"
      root.querySelectorAll(".artText").forEach((t) => (t.style.fontSize = s.size + "px"))
    }
    $("example").oninput = (e) => {
      example = e.target.value
      root
        .querySelectorAll(".artText")
        .forEach((t) => (t.textContent = example || get(t.closest("[data-row]").dataset.row).sample))
    }
    $("reset").onclick = () => {
      example = ""
      filterState = { s: "", tag: "", base: "", size: 36, order: "default" }
      if (location.hash.startsWith("#tag/")) location.hash = "fonts"
      else catalog()
    }
    $("more").onclick = () => {
      limit += 12
      draw()
    }
    draw()
  }
  const tests = {
    fa: "پنج‌شنبه، ساعت ۲۰:۰۷ · گچ‌پژوهی و یک پیام تازه! ۰. ۷۸",
    ar: "اللُّغَةُ العَرَبِيَّةُ، فِي بَيْتِي ٠. ٧٨، أهلاً وسهلاً",
    en: "Code 0O 1lI | 07:08 · The quick brown fox.",
    mix: "پ چ ژ گ ک ی • می‌روم، A7 ۰۷۸ ٠٧٨ 078.",
  }
  function detail(f) {
    const press = !!f.before
    root.innerHTML =
      '<div class="row">' +
      link("fonts", "← کتابخانه") +
      link("compare/" + f.id, "مقایسه") +
      '</div><section class="hero section">' +
      poster(f) +
      '<div class="info"><small>' +
      esc(f.tag) +
      " / " +
      (press
        ? f.focus
          ? "۰٫۴۰۰"
          : "۰٫۳۱۰"
        : f.kit
          ? f.optical
            ? "سری تازه"
            : "نسخهٔ دوم"
          : "اطلس ۰٫۳۰۰") +
      "</small><h1>حاجی " +
      esc(f.name) +
      "</h1><p>" +
      esc(f.note) +
      "</p>" +
      link("base/" + encodeURIComponent(f.base), f.base) +
      '<div class="actions">' +
      (f.kit
        ? action("install", f.kit, "نصب و وب · ZIP", "primary")
        : action("download", f.id, "دریافت خانواده", "primary")) +
      link("studio/maker/" + f.id, "ساخت پوستر") +
      cart(f) +
      favorites(f) +
      "</div></div></section>" +
      (f.kit ? '<div id="orbitDesk"></div>' : "") +
      FontGuide(f) +
      '<div class="panel stack"><h2>هر وزن با متن شما</h2><input id="spec" dir="auto" aria-label="متن نمونه" maxlength="220" value="' +
      esc(example || (f.kit ? f.sample : tests.fa)) +
      '"><div class="actions" id="spell" aria-live="polite"></div><div id="samples"></div></div>' +
      section("راهنما و بازخورد") +
      '<div class="actions">' +
      action("license", f.id, "مجوز و سازندگان") +
      action("note", f.id, "یادداشت شخصی") +
      link("lab/" + f.id, "آزمایشگاه") +
      '</div><p id="comment" class="panel"></p>' +
      section("کاربردهای مشابه") +
      '<div class="grid">' +
      active()
        .filter((x) => x.id !== f.id && x.tag === f.tag)
        .slice(0, 3)
        .map((x) => card(x))
        .join("") +
      "</div>"
    $("comment").textContent =
      state.notes[f.id] || "هنوز یادداشتی ننوشته‌اید. یادداشت فقط در همین مرورگر می‌ماند."
    $("samples").innerHTML = weights(f)
      .map(
        (w) =>
          '<div class="preview"><div class="row"><strong>وزن ' +
          fa(w) +
          "</strong>" +
          action("single", f.id, "WOFF2 ↓", "", 'data-w="' + w + '"') +
          "</div>" +
          sample(f.files[w], $("spec").value, "sample", 30) +
          "</div>",
      )
      .join("")
    const input = $("spec"),
      spell = $("spell")
    const paint = () =>
      $("samples")
        .querySelectorAll(".sample")
        .forEach((el) => (el.textContent = input.value))
    function suggest(chord = false) {
      paint()
      spell.replaceChildren()
      const raw = input.value
      const options = Chords.options(raw, items.map((x) => x.name).join(" "), chord)
      for (const { word, same } of options) {
        const button = document.createElement("button")
        button.textContent = word + " · " + (same ? "حروف یکسان با ترتیب یا تکرار متفاوت" : "یک تغییر املایی")
        button.dataset.word = word
        button.onclick = () => {
          input.value = word
          paint()
          const undo = document.createElement("button")
          undo.textContent = "واگرد"
          undo.onclick = () => {
            input.value = raw
            suggest()
          }
          spell.replaceChildren(undo)
        }
        spell.append(button)
      }
    }
    Chords.attach(input, suggest)
    input.oninput = (e) => {
      if (!e.isComposing) suggest()
      else {
        paint()
        spell.replaceChildren()
      }
    }
    input.oncompositionend = () => suggest()
    if (f.kit) Orbit($("orbitDesk"), f, font, action)
  }
  function compare(f, lab = false) {
    const select = (id) => items.map((a) => option(a.id, a.name + " · " + a.tag, id)).join("")
    const group = (id, i) =>
      '<div class="panel stack"><div class="picker"><select aria-label="خانواده ' +
      i +
      '" id="f' +
      i +
      '">' +
      select(id) +
      '</select><select id="w' +
      i +
      '" aria-label="وزن ' +
      i +
      '"></select></div><div id="result' +
      i +
      '"></div></div>'
    root.innerHTML =
      '<div class="stack"><h1>' +
      (lab ? "آزمایشگاه قلم" : "مقایسهٔ دو خانواده") +
      '</h1><div class="panel stack"><div class="actions">' +
      Object.keys(tests)
        .map((k, i) => action("lang", k, ["فارسی", "عربی", "English", "دوزبانه"][i]))
        .join("") +
      '</div><textarea id="testText" rows="2" dir="auto" aria-label="متن مقایسه" maxlength="700">' +
      esc(example || (f.kit ? f.sample : tests.fa)) +
      '</textarea><div class="split"><label>اندازه <output id="sz"></output><input type="range" id="fontSize" min="10" max="95" value="28"></label><label>فاصلهٔ سطر <output id="lh"></output><input id="lines" type="range" min="13" max="30" value="20"></label></div></div><div class="' +
      (lab ? "stack" : "split") +
      '">' +
      group(f.id, 1) +
      (lab ? "" : group(f.id === "Pixel" ? "Kadr" : "Pixel", 2)) +
      '</div><div class="row"><small>مقایسه با نسخهٔ قبلی همان خانواده است. اطلس فقط یک نسخه دارد.</small>' +
      action("print", "", "چاپ") +
      "</div></div>"
    let lang = "fa"
    const layout = () => {
      $("sz").textContent = fa($("fontSize").value) + " پیکسل"
      $("lh").textContent = fa($("lines").value / 10, 1)
      root.querySelectorAll(".sample").forEach((el) => {
        el.textContent = $("testText").value
        el.lang = lang
        el.style.fontSize = $("fontSize").value + "px"
        el.style.lineHeight = $("lines").value / 10
      })
    }
    for (const i of lab ? [1] : [1, 2]) {
      const family = $("f" + i),
        weight = $("w" + i)
      const paint = () => {
        const face = get(family.value),
          w = weight.value
        $("result" + i).innerHTML =
          (face.before
            ? '<div class="preview"><small>پیشین · ' +
              (face.focus ? "۰٫۳۱۰" : "۰٫۳۰۰") +
              "</small>" +
              sample(face.before[w], "") +
              "</div>"
            : "") +
          '<div class="preview"><strong>' +
          esc(face.name) +
          (face.before ? (face.focus ? " · ۰٫۴۰۰" : " · ۰٫۳۱۰") : " · اطلس") +
          "</strong>" +
          sample(face.files[w], "") +
          "</div>" +
          link("font/" + face.id, "جزئیات و دریافت")
        layout()
        load($("result" + i))
      }
      family.onchange = () => {
        const face = get(family.value)
        weight.innerHTML = weights(face)
          .map((w) => option(w, "وزن " + fa(w), heavy(face)))
          .join("")
        paint()
      }
      weight.onchange = paint
      family.onchange()
    }
    for (const id of ["testText", "fontSize", "lines"]) $(id).oninput = layout
    root.querySelectorAll("[data-act=lang]").forEach(
      (b) =>
        (b.onclick = () => {
          lang = b.dataset.id === "mix" ? "fa" : b.dataset.id
          $("testText").value = tests[b.dataset.id]
          layout()
        }),
    )
  }
  const cuts = [40, 14, 12, 7, 6, 5, 3, 1]
  const label = (n) => (n === 6 ? "۵ + ۱" : n === 1 ? "برترین" : fa(n) + " برتر")
  function ranking(n = 5) {
    if (!cuts.includes(n)) n = 5
    const list = items.slice(0, n)
    return (
      "<section>" +
      section("انتخاب کارگاه", action("top", n, "دریافت " + label(n) + " · ZIP")) +
      '<div class="tags levels">' +
      cuts.map((x) => link("top/" + x, label(x), x === n ? "current" : "")).join("") +
      '</div><p class="meta">اولویت طراحی برای کاربردهای شما، بدون رأی‌گیری عمومی. «جیبی» مکمل پنج انتخاب اصلی است.</p><div class="grid section">' +
      list
        .map(
          (f, i) =>
            '<div class="stack"><b>رتبهٔ ' + fa(i + 1) + " · " + esc(f.tag) + "</b>" + card(f) + "</div>",
        )
        .join("") +
      "</div></section>"
    )
  }
  function collection(k) {
    const list = state[k].map(get)
    root.innerHTML =
      '<div class="stack"><div class="row"><h1>' +
      (k === "cart" ? "سبد دریافت" : "علاقه‌مندی‌ها") +
      "</h1>" +
      (list.length ? action("bundle", k, "دریافت همهٔ وزن‌ها", "primary") : link("fonts", "انتخاب فونت")) +
      "</div><p>بستهٔ وب شامل WOFF2 و مجوزهاست. برای حذف، ردیف را به راست بکشید یا دکمهٔ حذف را بزنید.</p>" +
      (list
        .map(
          (f, i) =>
            '<div class="panel row collection" data-row="' +
            f.id +
            '">' +
            link("font/" + f.id, f.name) +
            sample(f.files[heavy(f)], f.sample) +
            '<div class="actions">' +
            (i ? action("up", f.id, "↑", "", 'aria-label="انتقال به بالا"') : "") +
            action(k, f.id, "حذف", "danger") +
            "</div></div>",
        )
        .join("") || '<p class="panel">هنوز قلمی انتخاب نشده است.</p>') +
      "</div>"
    root
      .querySelectorAll(".collection")
      .forEach((el) => DeskWidgets.swipe(el, () => el.querySelector(".danger").click()))
  }
  function admin() {
    root.innerHTML =
      '<div class="stack"><h1>مدیریت محلی</h1><p>تغییر نمایش فقط روی فهرست شخصی اثر دارد. رتبه‌بندی اصلی و فایل‌ها حفظ می‌شوند.</p><input id="q" type="search" aria-label="فیلتر جدول" placeholder="نام یا کاربرد …"><div class="panel tablewrap"><table><thead><tr><th>اولویت</th><th>خانواده</th><th>کاربرد</th><th>وزن</th><th>یادداشت</th><th>کتابخانه</th></tr></thead><tbody id="rows"></tbody></table></div></div>'
    refresh = () => {
      $("rows").innerHTML =
        filter(items, $("q").value)
          .map(
            (f) =>
              "<tr><td>" +
              fa(items.indexOf(f) + 1) +
              "</td><td>" +
              link("font/" + f.id, f.name) +
              "</td><td>" +
              esc(f.tag) +
              "</td><td>" +
              fa(weights(f).length) +
              "</td><td>" +
              action("note", f.id, state.notes[f.id] ? "ویرایش" : "افزودن") +
              "</td><td>" +
              action("hidden", f.id, state.hidden.includes(f.id) ? "نمایش" : "پنهان") +
              "</td></tr>",
          )
          .join("") || '<tr><td colspan="6">بدون نتیجه</td></tr>'
    }
    $("q").oninput = refresh
    refresh()
  }
  function faq(count = 8) {
    return [
      [
        "چطور نصب کنم؟",
        "برای سیستم‌عامل از بستهٔ TTF استفاده کنید. در صفحهٔ قلم، دریافت خانواده فایل‌های WOFF2 را به همراه مجوز تحویل می‌دهد.",
      ],
      [
        "چطور مقایسه کنم؟",
        "به مقایسه بروید و دو خانواده و وزن را انتخاب کنید. در آزمایشگاه متن و اندازهٔ مشترک را تغییر دهید.",
      ],
      ["آیا رتبه‌ها حاصل نظرسنجی‌اند؟", "خیر. ترتیب بر اساس کاربرد، آزمون فنی و تصمیم طراحی کارگاه است."],
      [
        "چطور اجازهٔ استفاده را بررسی کنم؟",
        "در صفحهٔ هر خانواده «مجوز و سازندگان» را باز کنید. مجوز همراه نسخه باید حفظ شود.",
      ],
      [
        "چرا رنگ یا زیرخط دیده نمی‌شود؟",
        "برخی محیط‌ها از COLRv1 یا calt پشتیبانی نمی‌کنند. از فونت ساده و پیش‌نمایش استودیو استفاده کنید.",
      ],
    ]
      .slice(0, count)
      .map(([q, a]) => "<details><summary>" + q + "</summary><p>" + a + "</p></details>")
      .join("")
  }
  function info(k) {
    const pages = {
      about: [
        "کارگاه حاجی فونت",
        "قلم‌های آزمایشی فارسی برای ریلز، متن، بازی و رابط کاربری. پروژه مستقل است و ارتباط تجاری با فونت‌ایران ندارد.",
      ],
      license: [
        "راهنمای مجوز",
        "قلم‌های این کتابخانه با مجوز آزاد OFL 1.1 عرضه می‌شوند. هنگام بازنشر، مجوز و نام سازندگان را نگه دارید. برای نسخهٔ تغییریافته نام‌های رزروشده را به کار نبرید. جزئیات و سهم‌های Apache در بستهٔ هر خانواده است.",
      ],
      verify: [
        "بررسی فایل",
        "فقط تطبیق محلی SHA-256 فایل WOFF2 با بایگانی این نسخه انجام می‌شود. نتیجه گواهی مالکیت یا مجوز تجاری نیست.",
      ],
      contact: [
        "ارتباط و همکاری",
        "گزارش مشکل را همراه با نام قلم، وزن، اندازه و دستگاه در بخش Issues پروژه ثبت کنید. متن پیش‌نویس زیر فقط دانلود می‌شود.",
      ],
      privacy: [
        "حریم خصوصی",
        "نام نمایشی، یادداشت و انتخاب‌ها فقط در مرورگر ذخیره می‌شوند. شبا و کد تمرینی به سرور ارسال یا ذخیره نمی‌شوند.",
      ],
      profile: [
        "حساب محلی",
        "این نمایه روی همین مرورگر است. حساب آنلاین یا تأیید هویت بانکی ندارد. فقط اطلاعات تمرینی وارد کنید.",
      ],
      gift: [
        "هدیه و تخفیف",
        "همهٔ خانواده‌ها رایگان‌اند. یک سبد بسازید و بستهٔ مجاز آن را با دیگران به اشتراک بگذارید.",
      ],
      blog: [
        "مجله و آموزش",
        "برای ارزیابی، یک متن را در دو قلم با اندازهٔ مشترک بنویسید. در موبایل از ۱۴ و ۱۶ پیکسل شروع کنید. برای تیتر عمودی، وزن ۸۰۰ برش و ۹۰۰ ضرب را مقایسه کنید.",
      ],
      faq: ["پرسش‌های متداول", ""],
    }
    const [title, text] = pages[k] || pages.about
    root.innerHTML =
      '<section class="stack panel guide"><h1>' +
      title +
      "</h1><p>" +
      text +
      '</p><div id="extra" class="stack"></div></section>'
    const box = $("extra")
    if (k === "verify") {
      box.innerHTML =
        '<label>انتخاب WOFF2<input id="check" type="file" accept=".woff2"></label><p role="status" id="checkResult"></p>'
      $("check").onchange = async (e) => {
        const f = e.target.files[0],
          out = $("checkResult")
        if (!f) return
        if (f.size > 2000000) {
          out.textContent = "بزرگ‌تر از فایل‌های این مجموعه"
          return
        }
        try {
          const hash = new Uint8Array(await crypto.subtle.digest("SHA-256", await f.arrayBuffer()))
          out.textContent =
            hashes[Array.from(hash, (n) => n.toString(16).padStart(2, "0")).join("")] ||
            "این فایل با بایگانی یکسان نیست."
        } catch {
          out.textContent = "مرورگر در این محیط از تطبیق فایل پشتیبانی نمی‌کند."
        }
      }
    } else if (k === "contact") {
      box.innerHTML =
        '<textarea id="draft" aria-label="پیش‌نویس" rows="5"></textarea><button id="draftSave">دریافت متن</button><a href="https://github.com/Haj-amirreza/Haji-Font/issues" target="_blank" rel="noopener noreferrer">گیت‌هاب · نیازمند اینترنت</a>'
      $("draftSave").onclick = () =>
        save(new Blob([$("draft").value], { type: "text/plain" }), "Haji-feedback.txt")
    } else if (k === "profile") {
      box.innerHTML =
        '<form id="user"><label>نام نمایشی<input id="nick" required maxlength="40" value="' +
        esc(state.nick) +
        '"></label><button class="primary">ذخیرهٔ محلی</button></form>' +
        link("saved", "علاقه‌مندی‌ها") +
        link("privacy", "حریم خصوصی")
      $("user").onsubmit = (e) => {
        e.preventDefault()
        state.nick = $("nick").value
        toast(persist() ? "نمایه ذخیره شد." : "فقط در این نشست نگه داشته شد.")
      }
      DeskWidgets.forms(box)
    } else if (k === "privacy") {
      box.innerHTML = '<button id="wipe">پاک کردن داده‌های شخصی این کارگاه</button>'
      $("wipe").onclick = () => {
        modal("پاک کردن انتخاب‌ها", '<button id="yes">پاک شود</button>')
        $("yes").onclick = () => {
          try {
            localStorage.removeItem(storage)
          } catch {}
          location.reload()
        }
      }
    } else
      box.innerHTML =
        k === "license"
          ? link("verify", "تطبیق فایل") + link("designers", "سازندگان")
          : k === "gift"
            ? link("cart", "سبد دریافت")
            : k === "faq"
              ? faq()
              : link("compare", "مقایسه") + link("numbers", "آزمون اعداد") + faq(2)
  }
  function menu() {
    $("mega").innerHTML =
      "<div><b>مجموعه‌ها</b>" +
      link("fonts", "همهٔ فونت‌ها") +
      link("top/5", "۵ انتخاب اصلی") +
      link("saved", "علاقه‌مندی‌ها") +
      link("admin", "مدیریت") +
      "</div>" +
      [
        ["متن و کاربرد", ["سند", "رابط", "بازی", "کدنویسی", "وب", "آموزش", "نگارش"]],
        ["عنوان و نمایش", ["ریلز", "تیتر", "پوستر", "موشن", "نشان"]],
      ]
        .map(
          ([label, arr]) =>
            "<div><b>" + label + "</b>" + arr.map((t) => link("tag/" + t, t)).join("") + "</div>",
        )
        .join("")
    $("hamb").onclick = () => $("hamb").setAttribute("aria-expanded", $("menu").classList.toggle("open"))
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        const d = $("menu").querySelector("details[open]")
        if (d) {
          d.open = false
          d.firstChild.focus()
        } else if ($("menu").classList.contains("open")) {
          $("hamb").click()
          $("hamb").focus()
        }
      }
    })
    document.addEventListener("click", (e) => {
      for (const d of $("menu").querySelectorAll("details"))
        if (!d.contains(e.target) || e.target.closest("a")) d.open = false
      if (
        $("menu").classList.contains("open") &&
        !e.target.closest("#hamb") &&
        (!e.target.closest("#menu") || e.target.closest("a"))
      )
        $("hamb").click()
    })
  }
  let page
  function route() {
    cleanup()
    cleanup = refresh = () => {}
    watch.disconnect()
    let arg, focusId
    try {
      ;[page, arg, focusId] = decodeURIComponent(location.hash.slice(1)).split("/")
    } catch {
      page = "home"
    }
    const f = get(arg) || items[0]
    if ($("dialog").open) $("dialog").close()
    page ||= "home"
    const desk = {
      selected: get(focusId),
      root,
      items,
      get,
      active,
      sample,
      heavy,
      font,
      favorites,
      load,
      save,
      state,
      persist,
      theme,
      toast,
      cuts,
      label,
    }
    DeskDesign.nav(page)
    if (page === "home") DeskDesign.home(desk)
    else if (page === "explore") cleanup = DeskDesign.explore(desk, arg)
    else if (page === "reader") DeskDesign.reader(desk)
    else if (page === "studio") cleanup = PenStudio(desk, arg)
    else if (page === "showcase") home()
    else if (page === "fonts") catalog()
    else if (page === "tag") catalog(arg)
    else if (page === "top") root.innerHTML = ranking(+arg)
    else if (page === "font") detail(f)
    else if (page === "lab" || page === "compare") compare(f, page === "lab")
    else if (page === "cart" || page === "saved") collection(page)
    else if (page === "admin") admin()
    else if (page === "numbers") cleanup = DeskCharts(root)
    else if (page === "controls")
      cleanup = DeskWidgets.controls(root, state, () => {
        theme()
        persist()
      })
    else if (page === "designers")
      root.innerHTML =
        '<h1>پایه‌ها و طراحان</h1><p>نام پدیدآورندگان در مجوز هر خانواده درج شده است.</p><div class="grid section">' +
        groups
          .map((g) =>
            link("base/" + encodeURIComponent(g), g + " · " + fa(items.filter((x) => x.base === g).length)),
          )
          .join("") +
        "</div>"
    else if (page === "base") {
      const list = items.filter((f) => f.base === arg)
      root.innerHTML =
        "<h1>" + esc(arg) + '</h1><div class="grid section">' + list.map((x) => card(x)).join("") + "</div>"
    } else info(page)
    load()
    root.focus({ preventScroll: true })
    window.scrollTo(0, 0)
    document.title = (root.querySelector("h1,h2")?.textContent || "خانه") + " | حاجی فونت"
  }
  root.addEventListener("click", (e) => {
    const b = e.target.closest("[data-act]")
    if (!b) return
    const { act, id, w } = b.dataset,
      f = get(id)
    if (act === "lang") return
    if (act === "prev" || act === "next") {
      slide = (slide + (act === "prev" ? -1 : 1) + 7) % 7
      home()
      load()
      root.querySelector("[data-act=" + act + "]").focus()
      return
    }
    if (act === "print") {
      window.print()
      return
    }
    if (act === "install") {
      const bytes = Uint8Array.from(atob($(id ? "kit-" + id : "install-pack").textContent), (c) =>
        c.charCodeAt(0),
      )
      save(new Blob([bytes], { type: "application/zip" }), "Haji-" + (id || "Focus") + ".zip")
      return
    }
    if (act === "top") {
      download(items.slice(0, +id))
      return
    }
    if (act === "bundle") {
      download(state[id].map(get))
      return
    }
    if (act === "single") {
      save(new Blob([bytes(f.files[w])], { type: "font/woff2" }), f.files[w])
      return
    }
    if (act === "download") {
      download([f])
      return
    }
    if (act === "license") {
      modal("مجوز و مشخصات نسخه", "<pre>" + esc(f.license.map((k) => notices[k]).join("\n\n")) + "</pre>")
      return
    }
    if (act === "note") {
      modal(
        "یادداشت برای " + f.name,
        '<form id="memo"><textarea aria-label="یادداشت" maxlength="600" rows="5" id="note">' +
          esc(state.notes[id] || "") +
          "</textarea><button>ذخیره</button></form>",
      )
      $("memo").onsubmit = (ev) => {
        ev.preventDefault()
        state.notes[id] = $("note").value.trim()
        $("dialog").close()
        if ($("comment")) $("comment").textContent = state.notes[id]
        refresh()
        toast(persist() ? "ذخیره شد." : "فقط در این نشست نگه داشته شد.")
      }
      return
    }
    if (act === "up") {
      const list = state[page],
        i = list.indexOf(id)
      if (i > 0) {
        list.splice(i, 1)
        list.splice(i - 1, 0, id)
        persist()
        collection(page)
        load()
        DeskWidgets.raise(root.querySelector('[data-row="' + id + '"]'), state.effects)
      }
      return
    }
    if (!["saved", "cart", "hidden"].includes(act)) return
    const list = state[act],
      i = list.indexOf(id),
      row = b.closest(".collection")
    if (i >= 0) list.splice(i, 1)
    else list.push(id)
    persist()
    const sync = () => {
      if (page === act) {
        collection(page)
        load()
      } else if (act === "hidden") refresh()
      else
        root.querySelectorAll('[data-act="' + act + '"][data-id="' + id + '"]').forEach((el) => {
          el.outerHTML = act === "saved" ? favorites(f) : cart(f)
        })
    }
    if (row && i >= 0) DeskWidgets.vanish(row, state.effects)
    sync()
    toast((i < 0 ? "اضافه شد · " : "حذف شد · ") + f.name, () => {
      if (i >= 0 && !list.includes(id)) list.splice(i, 0, id)
      else if (i < 0 && list.includes(id)) list.splice(list.indexOf(id), 1)
      persist()
      sync()
    })
  })
  menu()
  state.reader ||= DeskDesign.restore({ mode: state.dark ? "dark" : "light" })
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    if (state.reader.mode === "system") theme()
  })
  theme()
  $("qty").textContent = fa(state.cart.length)
  for (const weight of [400, 700]) {
    const face = new FontFace("Desk", bytes(get("Kadr").files[weight]), { weight: String(weight) })
    document.fonts.add(face)
    face.load().catch(() => toast("فونت رابط در دسترس نیست."))
  }
  window.addEventListener("hashchange", route)
  route()
})()
