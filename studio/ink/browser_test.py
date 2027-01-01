"""Optional Chromium QA. Run from repository root with Playwright installed."""

from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil
import tempfile
from PIL import Image


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=shutil.which("chromium"), args=["--no-sandbox"]
        )
        for width in (320, 375, 1280):
            p = browser.new_page(
                viewport={"width": width, "height": 830}, has_touch=width < 600
            )
            errors = []
            p.on("pageerror", lambda e: errors.append(str(e)))
            p.context.set_offline(True)
            p.set_content(Path("offline/Haji-Doodle.html").read_text())

            def get(k):
                return p.locator("#ink-" + k)

            def tap(k):
                (get(k).tap if width < 600 else get(k).click)(timeout=3000)

            # Observe a single pulse while the pointer remains over a control.
            if width == 1280:
                key = get("accept")
                shadow = "e=>getComputedStyle(e,'::before').boxShadow"
                assert key.evaluate(shadow) == "none"
                key.hover()
                key.evaluate("""e=>{const a=e.getAnimations({subtree:true}).find(a=>a.animationName==='tri-pulse')
                    a.pause(); a.currentTime=a.effect.getTiming().duration*.28}""")
                assert key.evaluate(shadow).count("rgb(") == 3
                key.evaluate(
                    "e=>e.getAnimations({subtree:true}).forEach(a=>a.finish())"
                )
                p.wait_for_timeout(50)
                assert key.evaluate(shadow) == "none"
                p.mouse.move(0, 0)
                track = get("progress").bounding_box()
                y = track["y"] + track["height"] / 2
                p.mouse.move(track["x"] + track["width"] * 0.54, y)
                p.mouse.down()
                p.mouse.move(track["x"] + track["width"] * 0.72, y, steps=6)
                p.mouse.up()
                assert int(get("progress").input_value()) > 54
                get("load").click()
            for key in ("a", "b"):
                tap(key)
                assert p.evaluate("document.body.scrollWidth <= innerWidth")
                small = p.evaluate(
                    """[...document.querySelectorAll('button,input,select')].filter(e=>e.offsetWidth&& (e.offsetWidth<44||e.offsetHeight<44)).map(e=>e.id)"""
                )
                assert not small, small
            get("b").focus()
            p.keyboard.press("ArrowRight")
            assert get("a").get_attribute("aria-selected") == "true"
            assert get("accept").is_enabled()
            with p.expect_download(timeout=4000) as down:
                tap("save")
            with tempfile.TemporaryDirectory() as td:
                name = Path(td) / "black.png"
                down.value.save_as(name)
                with Image.open(name) as pic:
                    assert pic.size == (1000, 700)
                    assert (
                        max(
                            b - r
                            for r, g, b, a in pic.convert("RGBA").get_flattened_data()
                        )
                        < 12
                    )
            tap("reject")
            assert get("accept").is_disabled()
            tap("undo")
            tap("accept")
            assert get("accept").is_disabled()
            tap("undo")
            tap("edit")
            assert get("edit").get_attribute("aria-checked") == "true"
            # Move the first edit handle with browser pen events and undo the edit.
            canvas = get("canvas")
            canvas.scroll_into_view_if_needed()
            session = p.context.new_cdp_session(p)
            start = canvas.evaluate("""el=>{
              const rect=el.getBoundingClientRect(), p=inkPatterns[0].points
              const xs=p.map(a=>a[0]),ys=p.map(a=>a[1])
              const w=Math.max(...xs)-Math.min(...xs),h=Math.max(...ys)-Math.min(...ys)
              const k=Math.min(710/w,518/h)
              el.addEventListener("pointerdown",e=>el.dataset.device=e.pointerType)
              return {x:rect.left+rect.width/2,y:rect.top+rect.height*(.5+(p[0][1]-Math.min(...ys)-h/2)*k/700)}
            }""")
            original = canvas.evaluate("el=>el.toDataURL()")
            for event, dx in [
                ("mousePressed", 0),
                ("mouseMoved", 18),
                ("mouseReleased", 18),
            ]:
                session.send(
                    "Input.dispatchMouseEvent",
                    dict(
                        type=event,
                        pointerType="pen",
                        button="left",
                        buttons=0 if event == "mouseReleased" else 1,
                        x=start["x"] + dx,
                        y=start["y"],
                        clickCount=1,
                    ),
                )
            assert canvas.get_attribute("data-device") == "pen"
            assert canvas.evaluate("el=>el.toDataURL()") != original
            tap("undo")
            assert canvas.evaluate("el=>el.toDataURL()") == original
            p.emulate_media(forced_colors="active")
            assert (
                canvas.evaluate("el=>getComputedStyle(el).backgroundColor")
                == "rgb(255, 255, 255)"
            )
            p.emulate_media(forced_colors="none")
            tap("edit")
            tap("clear")
            canvas = get("canvas")
            canvas.scroll_into_view_if_needed()
            # Browser touch stream dispatched through the normal Pointer Events path.
            points = p.evaluate("""()=>{const r=document.getElementById('ink-canvas').getBoundingClientRect()
              return inkPatterns[0].points.slice(0,55).map(([x,y])=>({x:r.left+r.width*(.5+x/52),y:r.top+r.height*(.5+y/43)}))}""")
            for i, point in enumerate(points):
                session.send(
                    "Input.dispatchTouchEvent",
                    {
                        "type": "touchMove" if i else "touchStart",
                        "touchPoints": [point],
                    },
                )
            session.send(
                "Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}
            )
            assert "قلب" in get("info").inner_text(), get("info").inner_text()
            tap("b")
            assert get("b").get_attribute("aria-selected") == "true"
            get("gain").focus()
            p.keyboard.press("ArrowRight")
            assert get("gain").input_value() == "36"
            p.locator(".volume").click() if width >= 600 else p.locator(".volume").tap()
            assert get("gain").input_value() == "0"
            p.locator(".volume").click() if width >= 600 else p.locator(".volume").tap()
            assert get("gain").input_value() == "36"
            get("grid").press("Space")
            assert get("grid").get_attribute("aria-checked") == "false"
            tap("busy")
            assert get("busy").get_attribute("aria-busy") == "true"
            p.emulate_media(reduced_motion="reduce")
            get("a").focus()
            assert (
                get("a").evaluate("e=>getComputedStyle(e,'::before').animationName")
                == "none"
            )
            assert not errors, errors
            print(
                width,
                "pen, contrast, touch, save, preview, undo, keyboard, reduced motion OK",
                flush=True,
            )
            p.close()
        browser.close()


if __name__ == "__main__":
    main()
