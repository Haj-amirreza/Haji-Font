function Picture(area, save, toast) {
  const tiles = JSON.parse(document.getElementById("pictureTiles").textContent)
  const keys = Object.keys(tiles).filter((k) => isNaN(Number(k)))
  const names = new Map(keys.map((k) => [tiles[k][0], k]))
  names.set("کوه", "peak")
  names.set("درخت", "pine")
  const q = (id) => area.querySelector("#" + id)
  area.innerHTML = `<section class="work stack pictureLab">
 <div class="row"><h2>حاجی تصویرساز</h2><button data-act="install" data-id="Picture">دریافت فونت</button></div>
 <div id="picStage"><div id="picLine" dir="ltr"></div></div>
 <div class="actions" id="picColors" role="group" aria-label="رنگ‌بندی"><button aria-pressed="true">روز</button><button aria-pressed="false">غروب</button><button aria-pressed="false">دریا</button></div>
 <label>واژه‌ها یا رقم‌ها<input id="picWords" dir="auto" maxlength="84" spellcheck="false" autocomplete="off" value="peak sun pine home"></label>
 <small id="picInfo" role="status"></small>
 <div class="picKeys">${keys.map((k) => `<button data-tile="${k}"><b dir="ltr">${k}</b>${tiles[k][0]}</button>`).join("")}</div>
 <div class="actions"><button id="picBack">واگرد</button><button id="picReset">پاک کردن</button><button id="picChart">نمودار</button><button id="picExample">منظرهٔ دیگر</button></div>
 <div class="actions"><button class="primary" id="picPNG">ذخیرهٔ PNG</button><button id="picSVG">ذخیرهٔ SVG</button><button id="picCopy">کپی متن قلم</button></div>
 <details><summary>راهنمای تایپ و نصب</summary><p>روی شکل‌ها بزن یا نامشان را به فارسی یا انگلیسی بنویس. در این ابزار «کوه خورشید کاج خانه» به کدهای انگلیسی قلم تبدیل می‌شود. اینجا فاصله‌ها حذف می‌شوند. تا ۱۲ شکل یا ۴۰ رقم را کنار هم بگذار. برای ساخت نمودار، هر رقم ارتفاع یک ستون است.</p>
 <p>فایل TTF را نصب کن. با قلم Haji Picture در یک سطر چپ‌به‌راست و بدون فاصله، <bdi>peaksunpinehome</bdi> یا <bdi>۱۳۸۹۴</bdi> را تایپ کن. واژه‌ها با قابلیت rlig در خود قلم جایگزین می‌شوند. رنگ‌ها به پشتیبانی COLR و CPAL نیاز دارند. برای نرم‌افزارهای ناسازگار از خروجی تصویر استفاده کن.</p>
 <div class="actions" dir="ltr">${keys.map((k) => `<span>${k} · ${tiles[k][0]}</span>`).join("")}</div></details>
 </section>`
  const input = q("picWords"),
    line = q("picLine"),
    info = q("picInfo")
  let parts = [],
    svg = "",
    example = 0
  const enabled = (ok) => {
    for (const id of ["picPNG", "picSVG", "picCopy"]) q(id).disabled = !ok
  }
  let palette = 0
  const colors = q("picColors")
  if (!CSS.supports("font-palette", "--sunset")) colors.hidden = true
  const palettes = colors.querySelectorAll("button")
  palettes.forEach(
    (button, i) =>
      (button.onclick = () => {
        palette = i
        area.querySelector(".pictureLab").dataset.palette = String(i)
        palettes.forEach((b, j) => b.setAttribute("aria-pressed", String(j === i)))
        show()
      }),
  )
  function show() {
    const raw = input.value
      .toLowerCase()
      .replace(/ي/g, "ی")
      .replace(/ك/g, "ک")
      .replace(/[آ-غف-ی]+/g, (word) => names.get(word) || word)
      .replace(/\s/g, "")
      .replace(/[۰-۹٠-٩]/g, (c) => String(c.charCodeAt(0) % 16))
    parts = raw.match(new RegExp(keys.join("|") + "|[0-9]", "g")) || []
    const unknown = parts.join("") !== raw
    const many = parts.filter((k) => k.length > 1).length > 12 || parts.length > 40
    const valid = !!raw && !unknown && !many
    enabled(valid)
    q("picBack").disabled = q("picReset").disabled = !input.value
    input.setAttribute("aria-invalid", String(unknown || many))
    info.textContent = unknown
      ? "واژه را کامل کن یا از دکمه‌های زیر انتخاب کن."
      : many
        ? "حداکثر ۱۲ شکل و ۴۰ جزء مجاز است."
        : raw
          ? parts.map((k) => tiles[k][0]).join("، ")
          : "از اینجا یک شکل انتخاب کن."
    line.textContent = valid ? raw : ""
    line.setAttribute("aria-label", info.textContent)
    if (!valid) return
    let x = 0
    const paths = parts
      .map((k) => {
        const g = `<g transform="translate(${x} 0)">${tiles[k][1].map(([color, d]) => `<path fill="#${color[palette]}" d="${d}"/>`).join("")}</g>`
        x += k.length === 1 ? 210 : 1000
        return g
      })
      .join("")
    line.style.fontSize = `min(230px,${100000 / x}cqw)`
    const bg = getComputedStyle(q("picStage")).backgroundColor
    svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${x} 1000" width="${x}" height="1000"><rect fill="${bg}" width="100%" height="100%"/><g transform="translate(0 1000) scale(1 -1)">${paths}</g></svg>`
  }
  function set(s) {
    input.value = s
    show()
  }
  input.oninput = show
  area.querySelectorAll("[data-tile]").forEach(
    (b) =>
      (b.onclick = () => {
        if (
          parts.filter((k) => k.length > 1).length < 12 &&
          parts.length < 40 &&
          input.value.length + b.dataset.tile.length + 1 <= 84
        )
          set((input.value + " " + b.dataset.tile).trim())
        else toast("یک جزء را حذف کن.")
      }),
  )
  q("picReset").onclick = () => set("")
  q("picChart").onclick = () => set("۱۳۵۴۲۶۸۹۷۴۳۶")
  q("picExample").onclick = () =>
    set(
      ["moon tower sea bird", "hill home pine peak cloud", "city bridge sun city", "peak sun pine home"][
        example++ % 4
      ],
    )
  q("picBack").onclick = () =>
    set(
      input.getAttribute("aria-invalid") === "true" ? input.value.slice(0, -1) : parts.slice(0, -1).join(" "),
    )
  q("picCopy").onclick = async () => {
    try {
      await navigator.clipboard.writeText(line.textContent)
      toast("متن قلم کپی شد.")
    } catch {
      input.value = line.textContent
      input.select()
      toast("متن را از کادر کپی کن.")
    }
  }
  const vector = () => new Blob([svg], { type: "image/svg+xml;charset=utf-8" })
  q("picSVG").onclick = () => save(vector(), "Haji-Picture.svg")
  q("picPNG").onclick = async () => {
    const url = URL.createObjectURL(vector())
    try {
      const img = document.createElement("img")
      img.src = url
      await img.decode()
      const c = document.createElement("canvas")
      c.width = Math.min(3600, img.naturalWidth)
      c.height = Math.round((c.width * 1000) / img.naturalWidth)
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height)
      c.toBlob((b) => (b ? save(b, "Haji-Picture.png") : toast("تصویر ذخیره نشد.")))
    } catch {
      toast("از خروجی SVG استفاده کن.")
    } finally {
      URL.revokeObjectURL(url)
    }
  }
  show()
  window.addEventListener("desk-theme", show)
  return () => window.removeEventListener("desk-theme", show)
}
