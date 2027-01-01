"""Offline responsive and interaction checks; print context-specific timing samples."""

import os
import shutil
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import sync_playwright


def run():
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path=shutil.which("chromium"),
            args=["--enable-unsafe-swiftshader"],
        )
        for w in [375, 1280, 320]:
            exercise(br, w)
        br.close()


def exercise(br, w):
    p = br.new_page(
        viewport={"width": w, "height": 880}, has_touch=w < 600, is_mobile=w < 600
    )
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on(
        "request",
        lambda r: errors.append(r.url[:100]) if r.url.startswith("http") else None,
    )
    p.set_default_timeout(6500)
    p.context.set_offline(True)
    p.set_content(Path("offline/Haji-Desk.html").read_text())

    def until(js):
        for _ in range(120):
            if p.evaluate(js):
                return
            p.wait_for_timeout(50)
        raise AssertionError(js)

    def check():
        assert not errors, errors
        assert p.evaluate("document.body.scrollWidth <= innerWidth"), (
            w,
            p.url,
            p.evaluate("document.body.scrollWidth"),
        )

    def click(q):
        b = p.locator(q).first
        (b.tap if w < 600 else b.click)()

    def go(route):
        p.evaluate("s=>{location.hash=s}", route)
        p.wait_for_timeout(120)
        check()

    p.wait_for_timeout(350)
    check()
    if os.getenv("SNAP"):
        p.screenshot(path=f"/tmp/shop{w}.png")
    click('[href="#top/3"]')
    until("document.querySelectorAll('.card').length===3")
    check()
    if w == 375:
        with p.expect_download() as dl:
            click("[data-act=top]")
        with ZipFile(dl.value.path()) as z:
            assert (
                not z.testzip()
                and len([n for n in z.namelist() if n.endswith("woff2")]) == 12
            )
    for k in ["Boresh", "Rava", "Kadr", "Zarb", "Pixel"]:
        go("lab/" + k)
        p.locator("#fontSize").fill("16")
        p.locator("#w1").select_option(index=0)
        for lang in ["fa", "ar", "mix", "en"]:
            click("[data-act=lang][data-id=" + lang + "]")
            until(
                "[...document.querySelectorAll('.sample')].length===2 && [...document.querySelectorAll('.sample')].every(e=>e.style.fontFamily.startsWith('HF'))"
            )
            check()
    if w == 375:
        go("lab/Boresh")
        p.wait_for_timeout(250)
        if os.getenv("SNAP"):
            p.screenshot(path="/tmp/compare375.png")
    for route in [
        "fonts",
        "font/Boresh",
        "compare",
        "top/40",
        "admin",
        "designers",
        "profile",
        "controls",
        "numbers",
    ]:
        go(route)
        if route == "fonts":
            p.fill("#query", "برش")
            assert p.locator(".card").count() == 1
        if route == "font/Boresh":
            click("[data-act=note]")
            p.fill("#note", "آزمون")
            click("#memo button")
            assert p.inner_text("#comment") == "آزمون"
            click("[data-act=saved]")
        if route == "profile":
            p.fill("#pin", "۱۲۳۴۵۶")
            p.fill("#iban", "IR062960000000100324200001")
            click("#practice button")
            assert p.get_attribute("#pin", "aria-invalid") == "false"
        if route == "controls":
            click("#glass")
            if w < 600:
                assert "glass" not in p.get_attribute("#playground", "class")
            p.select_option("#statusMode", "work")
            session = p.context.new_cdp_session(p)
            session.send("Performance.enable")

            def cpu(session=session):
                return next(
                    s["value"]
                    for s in session.send("Performance.getMetrics")["metrics"]
                    if s["name"] == "TaskDuration"
                )

            p.locator("#orb").scroll_into_view_if_needed()
            a = cpu()
            p.wait_for_timeout(1000)
            b = cpu()
            p.emulate_media(reduced_motion="reduce")
            assert (
                p.locator("#orb i").first.evaluate(
                    "e=>getComputedStyle(e).animationName"
                )
                == "none"
            )
            c = cpu()
            p.wait_for_timeout(1000)
            d = cpu()
            p.emulate_media(reduced_motion="no-preference")
            print(
                w,
                "orb main thread ms per second, active/reduced",
                round(1000 * (b - a), 2),
                round(1000 * (d - c), 2),
                flush=True,
            )
    click("#largeSet")
    until("document.querySelector('#statusLine').innerText.includes('۱۰۰٬۰۰۰')")
    print(
        w,
        p.inner_text("#statusLine"),
        p.evaluate(
            """()=>{let t=performance.now();DeskModel.summarize(DeskModel.market(100000),innerWidth);return (performance.now()-t).toFixed(2)}"""
        ),
        flush=True,
    )
    click("#badSet")
    p.wait_for_timeout(150)
    assert "خطا" in p.inner_text("#statusLine")
    click("#emptySet")
    p.wait_for_timeout(150)
    assert "وجود ندارد" in p.inner_text("#statusLine")
    go("saved")
    click(".danger")
    assert not p.locator(".collection:not(.dissolve):not(.fade)").count()
    click("#undo")
    p.wait_for_timeout(300)
    assert p.locator(".collection").count() == 1
    click("#theme")
    check()
    if w == 1280:
        assert (
            p.evaluate("""async()=>{let count=0;for(const value of Object.values(library.files)){
     const face=new FontFace("temp",Uint8Array.from(atob(value),c=>c.charCodeAt(0)));await face.load();count++
    }return count}""")
            == 408
        )
    print(w, "OK", flush=True)
    p.close()


if __name__ == "__main__":
    run()
