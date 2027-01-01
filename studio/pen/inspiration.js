function Inspiration(area, desk) {
  const { key, normalize: esc, fa } = DeskModel
  const refs = library.inspiration
  const themes = [...new Set(refs.map((r) => r.subject))]
  area.innerHTML = `<div class="stack"><p>بازآفرینی‌های متنی با قلم‌های حاجی را ببین. هر کارت، قلم به‌کاررفته در نمونه را باز می‌کند. نام طراح یا منبع در صورت شناسایی زیر نمونه آمده است.</p>
 <div class="refFilters"><input type="search" id="refQuery" placeholder="جست‌وجوی نام، منبع یا ویژگی" aria-label="جست‌وجوی الهام"><select id="refGroup" aria-label="دسته"><option value="">همهٔ دسته‌ها</option>${themes.map((t) => `<option>${esc(t)}</option>`).join("")}</select></div>
 <small id="refCount" role="status"></small><div id="refCards"></div></div>`
  const q = (id) => area.querySelector("#" + id)
  function render() {
    const needle = key(q("refQuery").value),
      group = q("refGroup").value
    const matches = refs
      .filter(
        (r) =>
          (!group || group === r.subject) &&
          key([...Object.values(r), desk.get(r.font).name].join(" ")).includes(needle),
      )
      .reverse()
    q("refCount").textContent = matches.length
      ? fa(matches.length) + " نمونه"
      : "نمونه‌ای پیدا نشد. عبارت کوتاه‌تری بنویس."
    q("refCards").innerHTML = matches
      .map((r) => {
        const f = desk.get(r.font)
        const lines = r.sample.split("|")
        const size = Math.min(
          lines.length > 3 ? 9 : lines.length > 1 ? 14 : 22,
          133 / Math.max(...lines.map((s) => s.length)),
        )
        return `<a class="refCard" href="#font/${f.id}" data-study="${r.id}">
      <div class="refArt" style="--tone:#${r.tone};--refSize:${size}cqw">${lines.map((s) => desk.sample(f.files[r.weight], s, "refText")).join("")}
        ${r.id === "20" ? spiral() : ""}</div>
      <div class="refCaption"><h3>${esc(r.title)}</h3>${r.credit ? `<small dir="auto">${esc(r.credit)}</small>` : ""}
       <p>${esc(r.study)}</p><small>قلم ${esc(f.name)} · ${fa(r.weight)}</small></div>
      </a>`
      })
      .join("")
    desk.load(q("refCards"))
  }
  function spiral() {
    // Adjacent Fibonacci squares with tangent quarter-circle arcs.
    return `<svg viewBox="-1 -1 91 57" role="img" aria-label="مارپیچ تقریبی نسبت طلایی" fill="none" stroke-width=".48"><path stroke="currentColor" opacity=".5" d="M0 0H89V55H0ZM55 0V55M55 34H89M68 34V55M55 42H68M63 34V42M63 39H68M65 39V42"/><path stroke="#10b88d" stroke-width=".85" d="M0 55A55 55 0 0 1 55 0A34 34 0 0 1 89 34A21 21 0 0 1 68 55A13 13 0 0 1 55 42A8 8 0 0 1 63 34A5 5 0 0 1 68 39A3 3 0 0 1 65 42A2 2 0 0 1 63 40"/></svg>`
  }
  q("refQuery").oninput = q("refGroup").onchange = render
  render()
}
