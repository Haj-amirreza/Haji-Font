const DeskWidgets = (() => {
  const $ = (k) => document.getElementById(k)
  const weak = () =>
    matchMedia("(max-width:640px)").matches ||
    navigator.hardwareConcurrency <= 4 ||
    navigator.deviceMemory <= 4 ||
    navigator.connection?.saveData
  const reduce = () => matchMedia("(prefers-reduced-motion: reduce)").matches
  function swipe(el, remove) {
    let start = null,
      x = 0
    el.onpointerdown = (e) => {
      if (!e.isPrimary || e.button !== 0 || e.target.closest("button,a")) return
      start = e.clientX
      x = 0
      el.setPointerCapture(e.pointerId)
    }
    el.onpointermove = (e) => {
      if (start !== null) {
        x = Math.max(0, Math.min(116, e.clientX - start))
        if (!reduce()) el.style.translate = x + "px"
      }
    }
    el.onpointercancel = () => {
      start = null
      el.style.translate = ""
    }
    el.onpointerup = () => {
      if (start !== null && x > 76) remove()
      el.onpointercancel()
    }
  }
  function vanish(el, enabled) {
    if (!enabled) return
    const r = el.getBoundingClientRect(),
      copy = el.cloneNode(true)
    copy.inert = true
    copy.setAttribute("aria-hidden", "true")
    Object.assign(copy.style, {
      position: "fixed",
      margin: 0,
      pointerEvents: "none",
      left: r.left + "px",
      top: r.top + "px",
      width: r.width + "px",
      height: r.height + "px",
      translate: "none",
    })
    copy.classList.add(weak() || reduce() ? "fade" : "dissolve")
    document.body.append(copy)
    setTimeout(() => copy.remove(), 280)
  }
  function raise(el, effects) {
    if (effects && !reduce())
      el.animate(
        [
          { transform: "translateY(22px)", opacity: 0.5 },
          { transform: "none", opacity: 1 },
        ],
        { duration: 165 },
      )
  }
  function forms(el) {
    el.insertAdjacentHTML(
      "beforeend",
      '<form id="practice" autocomplete="off" novalidate><h2>تمرین فرم فارسی</h2><p>هیچ کدی ارسال نمی‌شود. از کد واقعی و اطلاعات حساب خود استفاده نکنید.</p><label>کد نمایشی شش‌رقمی<input id="pin" inputmode="numeric" dir="ltr" maxlength="6" aria-describedby="otpResult"></label><output id="otpResult"></output><label>نمونهٔ شبا<input id="iban" dir="ltr" maxlength="40" aria-describedby="ibanResult" placeholder="IR…"></label><output id="ibanResult"></output><label>تاریخ نمونه<input type="date" id="day"></label><output id="jalali"></output><button>بررسی محلی</button></form>',
    )
    $("day").onchange = () => {
      $("jalali").textContent = $("day").value ? DeskModel.date($("day").valueAsDate) : ""
    }
    $("day").valueAsDate = new Date()
    $("day").onchange()
    $("practice").onsubmit = (e) => {
      e.preventDefault()
      let first
      for (const [id, target, test, msg] of [
        ["pin", "otpResult", DeskModel.otp, "شش رقم وارد کنید."],
        ["iban", "ibanResult", DeskModel.iban, "IR، ۲۴ رقم و رقم‌های کنترلی را بررسی کنید."],
      ]) {
        const ok = test($(id).value)
        $(id).setAttribute("aria-invalid", !ok)
        $(target).textContent = ok ? "قالب معتبر است." : msg
        if (!ok && !first) first = $(id)
      }
      first?.focus()
    }
  }
  function controls(root, state, commit) {
    root.innerHTML = `<div class="stack"><h1>آزمایش کنترل‌ها</h1><div class="split"><div class="panel stack">
  <label class="row"><input type="checkbox" id="motion" ${state.effects ? "checked" : ""}>حرکت و حل‌شدن هنگام حذف</label>
  <label class="row"><input type="checkbox" id="inkTheme" ${state.inkTheme ? "checked" : ""}>پخش جوهر هنگام تغییر تم</label><small>دکمهٔ ماه یا خورشید را بزن. در حالت کاهش حرکت یا مرورگر ناسازگار، تم بی‌درنگ عوض می‌شود.</small>
  <label class="row"><input type="checkbox" id="glass">شیشهٔ سبک آزمایشی</label><small id="support"></small>
  <label>عمق دکمه<input type="range" min="0" max="14" value="7" id="depth"></label>
  <label>رنگ زمینه<input type="range" min="0" max="360" value="213" id="hue"></label>
  <label>مدت حرکت به میلی‌ثانیه<input type="range" min="100" max="500" step="10" value="230" id="duration"></label>
  <label>وضعیت نمایشی دستیار<select id="statusMode"><option value="wait">انتظار</option><option value="work">پردازش</option><option value="reply">پاسخ</option><option value="error">خطا</option></select></label></div>
  <div id="playground" class="tri-zone panel stack"><div class="row"><button id="depthBtn" class="tri">آزمایش دکمه</button><button role="switch" aria-label="فعال کردن اندازه" aria-checked="true" class="tri switcher" id="enable"></button></div><label class="tri slider"><input aria-label="اندازهٔ نمونه" type="range" min="14" max="44" value="26" id="widgetSize"><output></output></label>
  <strong id="widgetText">به نام زیبایی</strong><div class="row"><div id="orb" aria-hidden="true">${"<i></i>".repeat(3)}</div><output id="orbLabel"></output></div><p>این نشانگر برای تمرین رابط است. مدل هوش مصنوعی در حال اجرا نیست.</p></div></div></div>`
    const demo = $("playground"),
      orb = $("orb")
    setupTri(root)
    $("glass").onchange = () => {
      let allowed = !weak() && !reduce() && CSS.supports("backdrop-filter", "blur(2px)")
      if ($("glass").checked && allowed) {
        const gl = document.createElement("canvas").getContext("webgl", { powerPreference: "low-power" })
        allowed = !!gl
        gl?.getExtension("WEBGL_lose_context")?.loseContext()
      }
      const show = $("glass").checked && allowed
      demo.classList.toggle("glass", show)
      $("support").textContent = show
        ? "سه کنترل با بازتاب CSS فعال‌اند."
        : $("glass").checked
          ? "به دلیل محدودیت دستگاه یا کاهش حرکت، نمای تخت فعال است."
          : "نمای تخت فعال است."
    }
    $("glass").onchange()
    for (const [id, unit] of [
      ["hue", ""],
      ["depth", "px"],
      ["duration", "ms"],
    ])
      $(id).oninput = (e) => demo.style.setProperty("--" + id, e.target.value + unit)
    $("widgetSize").oninput = (e) => ($("widgetText").style.fontSize = e.target.value + "px")
    $("enable").onchange = () =>
      ($("widgetSize").disabled = $("enable").getAttribute("aria-checked") === "false")
    $("statusMode").onchange = (e) => {
      orb.className = e.target.value
      $("orbLabel").textContent = e.target.selectedOptions[0].textContent
    }
    $("statusMode").dispatchEvent(new Event("change"))
    $("inkTheme").onchange = (e) => {
      state.inkTheme = e.target.checked
      commit()
    }
    $("motion").onchange = (e) => {
      state.effects = e.target.checked
      commit()
    }
    let timer
    $("depthBtn").onclick = (e) => {
      const b = e.currentTarget
      b.disabled = true
      b.setAttribute("aria-busy", "true")
      b.textContent = "در حال پردازش"
      $("statusMode").value = "work"
      $("statusMode").dispatchEvent(new Event("change"))
      timer = setTimeout(() => {
        b.disabled = false
        b.textContent = "دوباره امتحان کن"
        b.setAttribute("aria-busy", "false")
        $("statusMode").value = "reply"
        $("statusMode").dispatchEvent(new Event("change"))
      }, 850)
    }
    let visible = true
    const pause = () => orb.toggleAttribute("data-pause", !visible || document.hidden)
    const obs = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting
      pause()
    })
    obs.observe(orb)
    document.addEventListener("visibilitychange", pause)
    window.addEventListener("resize", $("glass").onchange)
    return () => {
      clearTimeout(timer)
      obs.disconnect()
      document.removeEventListener("visibilitychange", pause)
      window.removeEventListener("resize", $("glass").onchange)
    }
  }
  return { forms, swipe, vanish, raise, controls }
})()
