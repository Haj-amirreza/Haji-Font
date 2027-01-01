// The two controls drive real files and one shared type size.
function Orbit(root, family, load, action) {
  const digits = (n) => Number(n).toLocaleString("fa-IR")
  const weights = Object.keys(family.files)
  const captions = family.optical ? ["تیتر", "ریز"] : ["نسخهٔ دوم", "نسخهٔ اول"]
  const ids = [family.kit, family.otherKit]
  const start = family.id === "Ravaq" || family.id === "Bogzar" ? 1 : 2
  root.innerHTML = `<section class="machine" aria-label="میز مقایسه">
    <div class="cutHeader"><h2>میز مقایسه</h2><button type="button" class="resetCuts">بازنشانی</button></div>
    <input class="typeCuts" aria-label="متن مقایسه" maxlength="120" dir="auto" placeholder="متن خودت را بنویس">
    <div class="toolsCuts">
      <div class="keysCuts" role="group" aria-label="وزن" dir="ltr">
      ${weights.map((w) => `<button type="button" aria-label="وزن ${digits(w)}" data-cut="${w}">${digits(w)}</button>`).join("")}</div>
      <div class="dialLine">
        <output></output>
        <div class="knob" role="slider" aria-label="اندازهٔ مقایسه" tabindex="0" aria-valuemin="14" aria-valuemax="96" dir="ltr"><i></i></div>
      </div>
    </div>
    <div class="cutPair">${captions
      .map(
        (title, i) => `<section>
    <div class="cutHeader"><b>${title}</b>${action("install", ids[i], "دریافت " + title, "takeCut")}</div>
    <div class="cutText" dir="auto"></div></section>`,
      )
      .join("")}</div>
    <p></p>
    <details class="blueprint"><summary>هندسهٔ «${family.name}» در ${captions[0]}</summary>
    <div class="cutHeader"><label><input type="checkbox" class="guides" checked> خطوط راهنما</label><a class="plateLink">دریافت SVG</a></div>
    <div class="plate"></div><p class="planNote"></p></details>
    ${family.geometry ? '<details class="drawing"><summary>هندسهٔ «و» در نسخهٔ تیتر</summary><div class="plan"></div></details>' : ""}
  </section>`
  const q = (s) => root.querySelector(s)
  const input = q(".typeCuts"),
    knob = q(".knob"),
    panes = [...root.querySelectorAll(".cutText")]
  const keys = [...root.querySelectorAll("[data-cut]")]
  q("p").textContent = family.change
  function render() {
    for (const node of panes) node.textContent = input.value || family.name
  }
  const toggle = q(".guides")
  let activeWeight
  function blueprint(w) {
    activeWeight = w
    const {em,box,path,handles,rays,knots,circles}=family.plans[w]
    const [left,top,width,height]=box
    const unit=em/10
    const mark=em/100
    const id="orbitGrid"+family.id
    const guides=toggle.checked
    const svg=`<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="ساختار نام ${family.name} در وزن ${digits(w)}" viewBox="${box.join(' ')}">
      <rect x="${left}" y="${top}" width="${width}" height="${height}" fill="${guides?'#fcf8ed':'#fff'}"/>
      <g transform="scale(1 -1)">
      ${guides?`<defs><pattern id="${id}" patternUnits="userSpaceOnUse" width="${unit}" height="${unit}"><path d="M0 ${unit}V0H${unit}" fill="none" stroke="#b6c8d3" stroke-width="${mark*.33}"/></pattern></defs>
      <rect x="${left}" y="${-top-height}" width="${width}" height="${height}" fill="url(#${id})"/>
      <path d="${rays}" fill="none" stroke="#647c9f" stroke-opacity=".52" stroke-width="${mark*.26}"/>`:""}
      <path d="${path}" fill="${guides?'#293448':'#000'}" fill-opacity="${guides?.76:1}"/>
      ${guides?`<g stroke="#2184b5" stroke-width="${mark*.42}" fill="none">
        <path d="M${left} 0h${width}"/>
        ${circles.map(([x,y,r])=>`<circle cx="${x}" cy="${y}" r="${r}"/>`).join("")}
        <path d="${handles}" stroke="#e35e29"/>
        </g>
        <g fill="#172438" stroke="#fff" stroke-width="${mark*.27}">${knots.map(([x,y])=>`<circle cx="${x}" cy="${y}" r="${mark}"/>`).join("")}</g>`:""}
      </g></svg>`
    q(".plate").innerHTML=svg
    q(".plateLink").href="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(svg)
    q(".plateLink").download=family.kit+"-"+w+".svg"
    q(".planNote").textContent=digits(w)+" · "+(guides?"هر خانه یک‌دهم اِم است. نقطه‌ها روی دورخط‌اند و خطوط نارنجی جهت مماس را نشان می‌دهند."+(circles.length?" دایره‌های آبی تقریب قوس‌اند.":""):"بررسی فرم سیاه روی سفید")
  }
  toggle.onchange=()=>blueprint(activeWeight)
  let revision = 0
  async function weight(w) {
    const seq = ++revision
    blueprint(w)
    if (family.geometry) {
      const { path, x, y, stem, alef, dot, over, radii } = family.geometry[w]
      const circles = radii ? radii.map((r) => `<circle cx="${x}" cy="${y}" r="${r}"/>`).join("") : ""
      q(".plan").innerHTML =
        `<svg viewBox="-130 -850 850 1240" aria-label="دورخط واقعی حرف و و خطوط اندازه‌گیری" role="img">
        <g transform="scale(1 -1)"><path fill="currentColor" d="${path}"/>
          <g fill="none" stroke="var(--brand,#3156ee)" stroke-width="4">
            ${circles}<path stroke-dasharray="10 8" d="M${x} -325V820M-110 ${y}H700 M-110 ${y * 2}H700"/>
            <path d="M-110 0H700 M-110 ${alef}H700"/>
            <circle cx="${x}" cy="${y}" r="8"/>
          </g>
        </g></svg>
        <div>وزن ${digits(w)} در شبکهٔ ۱۰۰۰ واحدی<br>ارتفاع الف ${digits(alef)}<br>ضخامت پایه ${digits(stem)}<br>اندازهٔ مبنای نقطه ${digits(dot)}<br>امتداد قوس از کرسی ${digits(over)}
          ${radii ? `<br>شعاع بیرونی ${digits(radii[0])} و درونی ${digits(radii[1])}` : ""}
        </div>`
    }
    for (const key of keys) key.setAttribute("aria-pressed", String(key.dataset.cut === w))
    try {
      const faces = await Promise.all([family.files[w], family.other[w]].map(load))
      if (seq !== revision) return
      panes.forEach((node, i) => {
        node.style.fontFamily = faces[i]
      })
    } catch {
      if (seq === revision) q("p").textContent = "بارگذاری این وزن انجام نشد. وزن دیگری را امتحان کن."
    }
  }
  let size = 0
  function turn(n) {
    size = Math.max(14, Math.min(96, Math.round(n)))
    knob.setAttribute("aria-valuenow", String(size))
    knob.setAttribute("aria-valuetext", digits(size) + " پیکسل")
    knob.style.setProperty("--spin", -136 + (272 * (size - 14)) / 82 + "deg")
    q("output").textContent = digits(size) + " پیکسل"
    root.style.setProperty("--cutSize", size + "px")
  }
  let drag
  knob.onpointerdown = (e) => {
    if (!e.isPrimary || e.button !== 0) return
    knob.setPointerCapture(e.pointerId)
    drag = { x: e.clientX, y: e.clientY, size, id: e.pointerId }
    knob.classList.add("engaged")
  }
  knob.onpointermove = (e) => {
    if (drag?.id === e.pointerId) turn(drag.size + (e.clientX - drag.x + drag.y - e.clientY) / 1.7)
  }
  knob.onpointerup = (e) => {
    if (drag?.id !== e.pointerId) return
    if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) < 3) {
      const r = knob.getBoundingClientRect()
      turn(drag.size + (e.clientX > r.left + r.width / 2 ? 2 : -2))
    }
  }
  knob.onlostpointercapture = () => {
    drag = null
    knob.classList.remove("engaged")
  }
  knob.onkeydown = (e) => {
    const n = {
      ArrowLeft: -1,
      ArrowDown: -1,
      ArrowRight: 1,
      ArrowUp: 1,
      PageDown: -8,
      PageUp: 8,
      Home: -100,
      End: 100,
    }[e.key]
    if (n) {
      e.preventDefault()
      turn(size + n)
    }
  }
  function reset() {
    toggle.checked = true
    input.value = family.sample
    render()
    turn(window.innerWidth < 600 ? 30 : 44)
    weight(weights[start])
  }
  for (const key of keys) key.onclick = () => weight(key.dataset.cut)
  input.oninput = render
  q(".resetCuts").onclick = reset
  reset()
}
