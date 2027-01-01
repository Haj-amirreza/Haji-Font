// Short, offline previews. All moving elements have a complete resting frame.
function Motion(route, icon, label) {
  const key = route.split("/").pop()
  const text = (t, y = 51, size = 31, cls = "") =>
    `<text x="90" y="${y}" text-anchor="middle" direction="auto" font-size="${size}" class="${cls}">${t}</text>`
  const path = (d, cls = "") => `<path d="${d}" class="${cls}" pathLength="100"/>`
  const line = path("M23 61H157", "fine")
  const cursor = path("M55 25V58", "cursor")
  const glass = `<g class="scan"><circle cx="84" cy="38" r="20" fill="var(--surface)" fill-opacity=".64"/>${path("M99 53l13 13")}</g>`
  const code = `<g class="draw">${path("M31 25h27m10 0h30m9 0h18M47 41h33m10 0h19M31 57h15m12 0h68", "thin")}${path("M144 26l-9 13 9 13", "pop")}</g>`
  const pair = (a, b) => text(a, 51, 29, "beforeWord") + text(b, 51, 29, "afterWord")
  const pen = `<g class="writeNib">${path("M123 23l8 8-22 21-10 2 2-10zM120 26l8 8", "thin")}</g>`
  const stack = `<g class="fan">${[
    [-18, -13],
    [17, 13],
    [0, 0],
  ]
    .map(
      ([x, r], j) =>
        `<g transform="translate(${x} 0) rotate(${r} 90 40)"><rect x="63" y="11" width="54" height="58" rx="7" fill="var(--surface)" stroke-width="2"/>${text(["پ", "ن", "آ"][j], 51, 27)}</g>`,
    )
    .join("")}</g>`
  const charts = Array.from(
    { length: 7 },
    (_, i) =>
      `<rect class="grow" x="${42 + i * 14}" y="${61 - [12, 29, 17, 38, 22, 34, 46][i]}" width="9" height="${[12, 29, 17, 38, 22, 34, 46][i]}" rx="2" fill="currentColor" stroke="none" style="animation-delay:${i * 0.12}s"/>`,
  ).join("")
  const frames = {
    hand:
      line +
      path(
        "M32 52C76 -1 83 10 58 41Q38 62 44 41C57 13 86 66 96 37Q82 60 104 45Q117 34 112 41Q108 48 131 40L147 36",
        "draw",
      ) +
      pen,
    doodle:
      path("M90 64Q47 43 58 24Q70 5 90 26") +
      path("M90 26Q110 5 122 24Q134 43 90 64", "draw pop") +
      path("M134 18h12m-6 -6v12M36 44h10m-5 -5v10", "spark thin"),
    type:
      pair("سلما", "سلام") +
      path("M55 59l5 -4 5 4 5 -4 5 4 5 -4 5 4 5 -4 5 4 5 -4 5 4 5 -4 5 4", "beforeWord thin") +
      path("M128 42l6 6 11-15", "afterWord thin"),
    editor: line + pair("می نویسم", "می‌نویسم") + path("M87 60v-6m-8 6 8 6 8-6", "draw thin"),
    syntax: code,
    plain: pair("به منظور", "برای") + path("M43 61h94", "beforeWord thin"),
    maker: `<g class="fan"><rect x="63" y="9" width="54" height="62" rx="3" fill="var(--surface)" stroke-width="2"/><circle cx="99" cy="30" r="9" stroke="none" fill="currentColor"/>${path("M68 54l14-20 12 16 8-8 10 12M72 61h36", "thin")}</g>`,
    markup: pair("**متن**", "متن") + cursor,
    SignalCode: code + path("M135 62h16", "cursor"),
    Proof: text("درخت") + path("M51 61q5-7 10 0t10 0t10 0t10 0t10 0t10 0t10 0", "draw thin"),
    arcade:
      path("M25 61h130", "thin") +
      `<g class="jumpDot">${path("M49 55V36h6v-6h18v6h6v19h-6v-6H55v6z", "thin")}<circle cx="68" cy="39" r="1.5"/></g>` +
      path("M98 55v-7m15-3v-7m15-3v-7", "spark"),
    maze:
      path("M46 25V14h88v50H46V40h22V27h22v24h22V28h22M68 64V53", "thin") +
      `<circle class="mazeDot" cx="39" cy="32" r="4"/>`,
    movie: text("قلم", 48, 35, "fan") + line + path("M40 57v8m100-8v8M82 57v8", "thin"),
    atlas: stack,
    archive: stack,
    classic: line + pair("آ", "آوا"),
    inspiration: stack,
    lab: text("خوانا") + glass,
    compare: pair("الف", "ب") + line,
    reader: text("بخوان") + cursor,
    numbers: charts,
    controls:
      path("M35 24h110M35 41h110M35 58h110", "thin") +
      `<g class="scan" fill="var(--surface)"><circle cx="66" cy="24" r="6"/><circle cx="114" cy="41" r="6"/><circle cx="82" cy="58" r="6"/></g>`,
    admin: code,
    verify: `<circle cx="90" cy="40" r="26" stroke-width="2"/>` + path("M75 41l10 10 20-24", "draw"),
  }
  const scene =
    key === "picture"
      ? '<span class="miniFont" dir="ltr">peaksunpinehome</span>'
      : `<svg viewBox="0 0 180 80" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">${frames[key] || stack}</svg>`
  return `<a class="toolCard" href="#${route}"><span class="toolDemo" aria-hidden="true">${scene}</span><span class="toolTitle">${DeskDesign.icon(icon)}${label}</span></a>`
}
