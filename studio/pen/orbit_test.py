"""Exercise all fifteen pairs without network and compare four cuts on each."""

import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


def test():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        p = browser.new_page(
            viewport={"width": 390, "height": 850}, is_mobile=True, has_touch=True
        )
        errors = []
        p.on("pageerror", lambda error: errors.append(str(error)[:160]))
        p.on(
            "request",
            lambda r: errors.append(r.url[:120]) if r.url.startswith("http") else None,
        )
        p.context.set_offline(True)
        p.set_content(Path("docs/orbits/Haji-Orbits.html").read_text())
        assert (
            p.evaluate(
                "async()=> (await Promise.all([...document.fonts].map(f=>f.load()))).length"
            )
            == 120
        )
        assert p.locator("nav button").count() == 15
        p.screenshot(path="docs/orbits/phone.png")
        p.locator(".drawing summary").tap()
        assert p.locator(".plan circle").count() == 3
        p.locator(".knob").scroll_into_view_if_needed()
        b = p.locator(".knob").bounding_box()
        x, y = b["x"] + 31, b["y"] + 31
        p.mouse.move(x, y)
        p.mouse.down()
        p.mouse.move(x + 32, y - 25, steps=5)
        p.mouse.up()
        assert int(p.locator(".knob").get_attribute("aria-valuenow")) > 45
        p.locator(".knob").press("Home")
        assert p.locator(".knob").get_attribute("aria-valuenow") == "14"
        p.locator(".resetCuts").tap()
        for width in [320, 390, 768, 1220]:
            p.set_viewport_size({"width": width, "height": 920})
            assert p.evaluate("document.body.scrollWidth <= innerWidth"), width
        p.evaluate("window.scrollTo(0,0)")
        p.locator(".resetCuts").click()
        p.locator(".machine").screenshot(path="docs/orbits/geometry.png")
        p.locator(".blueprint summary").click()
        p.locator(".blueprint").screenshot(path="docs/orbits/construction.png")
        p.locator(".guides").uncheck()
        assert not p.locator(".plate circle").count()
        with p.expect_download() as svg:
            p.locator(".plateLink").click()
        assert b'<path' in svg.value.path().read_bytes()
        p.emulate_media(color_scheme="dark", reduced_motion="reduce")
        p.set_viewport_size({"width": 320, "height": 850})
        for button in p.locator("nav button").all():
            button.click()
            p.locator(".blueprint summary").click()
            p.fill(".typeCuts", "آزمون ۱۴۰۵")
            for key in p.locator("[data-cut]").all():
                key.click()
                weight = key.get_attribute("data-cut")
                assert p.locator(".plateLink").get_attribute("download").endswith(weight+".svg")
                assert p.locator(".plate circle").count() > 5
                p.wait_for_function(
                    'w=>[...document.querySelectorAll(".cutText")].every(n=>n.style.fontFamily.endsWith(w))',
                    arg=weight,
                )
                assert p.locator(".cutText").all_text_contents() == ["آزمون ۱۴۰۵"] * 2
                assert p.evaluate("document.body.scrollWidth <= innerWidth")
            assert p.locator(".takeCut").count() == 2
        assert not errors, errors
        print(
            "All 120 cuts, 15 pairs, pointer/keyboard, RTL, dark mode, 320 to 1220 OK"
        )
        browser.close()


if __name__ == "__main__":
    test()
