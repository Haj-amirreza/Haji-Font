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
            tap("edit")
            tap("clear")
            canvas = get("canvas")
            canvas.scroll_into_view_if_needed()
            # Browser touch stream dispatched through the normal Pointer Events path.
            session = p.context.new_cdp_session(p)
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
                "touch, save, preview, undo, keyboard, reduced motion OK",
                flush=True,
            )
            p.close()
        browser.close()


if __name__ == "__main__":
    main()
