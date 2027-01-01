"use client"
import React from "react"

// For a Next.js public/ directory or an existing React app. The standalone
// document owns the data and the local state. No iframe scripting bridge.
export function HajiDesk({ src = "/Haji-Desk.html", view = "top/5", height = "90dvh" }) {
  return (
    <iframe
      title="کتابخانهٔ محلی حاجی فونت"
      src={src + "#" + encodeURI(view)}
      lang="fa"
      dir="rtl"
      style={{ border: 0, width: "100%", height, minHeight: 520, colorScheme: "normal" }}
    />
  )
}

export function SampleButton({ depth = 6, hue = 210, duration = 180, children = "پیش‌نمایش", ...props }) {
  return (
    <button
      type="button"
      className="haji-depth"
      style={{
        "--drop": Math.min(14, Math.max(0, depth)) + "px",
        "--hue": hue,
        "--speed": Math.min(500, Math.max(0, duration)) + "ms",
      }}
      {...props}
    >
      {children}
    </button>
  )
}
