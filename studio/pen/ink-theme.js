// Optional, short ink reveal. No screenshots or external textures.
const InkTheme = (() => {
  let running
  return (state, button, update) => {
    if (running) {
      running.skipTransition()
      running = null
      update()
      return
    }
    if (
      !state.inkTheme ||
      !state.effects ||
      !document.startViewTransition ||
      matchMedia("(prefers-reduced-motion: reduce)").matches ||
      navigator.deviceMemory <= 2 ||
      navigator.hardwareConcurrency <= 2
    ) {
      update()
      return
    }
    const b = button.getBoundingClientRect(),
      cx = b.x + b.width / 2,
      cy = b.y + b.height / 2
    const radius = Math.hypot(Math.max(cx, window.innerWidth - cx), Math.max(cy, window.innerHeight - cy))
    const frame = (t) => {
      const coords = Array.from({ length: 96 }, (_, i) => {
        const a = (2 * Math.PI * i) / 96
        const pulse = Math.pow((1 + Math.cos(9 * a + 0.5 * Math.sin(4 * a))) / 2, 5)
        const r = radius * (1.03 * t + Math.sin(Math.PI * t) * (0.23 * pulse + 0.04 * Math.sin(5 * a + t)))
        return `${cx + Math.cos(a) * r}px ${cy + Math.sin(a) * r}px`
      })
      return { clipPath: "polygon(" + coords.join(",") + ")" }
    }
    const current = (running = document.startViewTransition(update))
    current.ready
      .then(() => {
        document.documentElement.animate([0, 0.1, 0.28, 0.55, 0.8, 1].map(frame), {
          duration: 480,
          easing: "cubic-bezier(.28,.76,.5,1)",
          pseudoElement: "::view-transition-new(root)",
        })
      })
      .catch(() => {})
    current.finished.finally(() => {
      if (running === current) running = null
    })
  }
})()
