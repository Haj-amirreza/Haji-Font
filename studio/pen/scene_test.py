"""Exercise the single-file studio and downloads through a loopback-only server."""

import shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


def check():
    http = ThreadingHTTPServer(
        ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory="offline")
    )
    Thread(target=http.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{http.server_port}/Haji-Desk.html"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        p = browser.new_page(
            viewport={"width": 390, "height": 854}, is_mobile=True, has_touch=True
        )
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)[:180]))
        p.on(
            "request",
            lambda r: (
                errors.append(r.url[:100])
                if r.url.startswith("http") and r.url != url
                else None
            ),
        )
        p.add_init_script(
            """if(window===top) localStorage.setItem('haji-desk-v1',JSON.stringify({saved:['Kadr'],cart:['Zarb','Kadr']}))"""
        )
        p.goto(url, timeout=120000)
        p.wait_for_selector(".chosen")

        def go(route, selector):
            p.evaluate("s=>location.hash=s", route)
            p.wait_for_selector(selector)
            p.wait_for_timeout(330)
            assert not errors, errors
            print(route, flush=True)

        def sizes():
            for w in [320, 390, 820, 1366, 390]:
                p.set_viewport_size({"width": w, "height": 854})
                assert p.evaluate("document.body.scrollWidth<=innerWidth"), (p.url, w)

        def capture(name):
            p.wait_for_timeout(400)
            p.screenshot(path=f"docs/pen/{name}.png")

        assert not p.locator('.buy,#qty,[href="#cart"],[data-act=cart]').count()
        go("saved", ".collection")
        assert p.locator(".collection").count() == 2
        go("studio", ".toolDemo")
        sizes()
        assert p.locator(".toolCard").first.bounding_box()["height"] > 120
        assert (
            p.locator(".toolDemo .draw").first.evaluate(
                "e=>getComputedStyle(e).animationName"
            )
            == "penStroke"
        )
        p.emulate_media(reduced_motion="reduce")
        assert (
            p.locator(".toolDemo .draw").first.evaluate(
                "e=>getComputedStyle(e).animationName"
            )
            == "none"
        )
        capture("studio")
        p.locator('.toolCard[href="#studio/picture"]').tap()
        p.wait_for_selector("#picWords")
        p.evaluate("document.fonts.ready")
        sizes()
        capture("picture")
        assert p.locator("#picLine").inner_text() == "peaksunpinehome"
        p.fill("#picWords", "کوه خورشید کاج خانه")
        assert p.locator("#picLine").text_content() == "peaksunpinehome"
        p.locator("#picColors button").nth(1).click()
        for sel, data in [
            ("#picSVG", b"<path"),
            ("#picPNG", b"PNG"),
            (".pictureLab [data-act=install]", b"PK"),
        ]:
            with p.expect_download(timeout=7000) as dl:
                p.locator(sel).click()
            body = dl.value.path().read_bytes()
            assert data in body
            if data == b"PK":
                assert body == Path("docs/letterforms/Haji-Picture.zip").read_bytes()
        p.locator("#picChart").tap()
        assert p.locator("#picLine").inner_text() == "135426897436"
        p.fill("#picWords", "wrong")
        assert p.locator("#picSVG").is_disabled()
        p.locator("#picReset").click()
        p.locator("[data-tile=moon]").click()
        assert p.locator("#picLine").inner_text() == "moon"
        go("studio/plain", "#plainText")
        p.fill("#plainText", "در حال حاضر باران می‌بارد.")
        p.locator("#plainProof button").click()
        p.locator("#shorten").click()
        assert p.input_value("#plainText") == "اکنون باران می‌بارد."
        p.locator("#undoText").click()
        assert p.input_value("#plainText").startswith("در حال حاضر")
        go("studio/inspiration", ".refArt")
        sizes()
        assert p.locator(".refCard").count() == 20
        capture("inspiration")
        p.fill("#refQuery", "رایتل")
        assert p.locator(".refCard").count() == 1
        p.locator(".refCard").click()
        p.wait_for_selector("#spec")
        go("studio/doodle", "iframe")
        frame = p.frame_locator("iframe")
        cv = frame.locator("#ink-canvas")
        cv.wait_for()
        p.wait_for_timeout(460)
        capture("doodle-light")
        box = cv.bounding_box()
        p.mouse.move(box["x"] + 35, box["y"] + 32)
        p.mouse.down()
        p.mouse.move(box["x"] + 140, box["y"] + 85, steps=12)
        p.mouse.up()
        before = cv.evaluate("c=>{c.dataset.live='yes';return c.toDataURL()}")
        p.locator("#theme").click()
        p.wait_for_timeout(220)
        assert frame.locator("html").get_attribute("data-desk") == "dark"
        assert cv.get_attribute("data-live") == "yes"
        assert cv.evaluate("c=>c.toDataURL()") != before
        capture("doodle-dark")
        go("reader", "#reading")
        p.emulate_media(color_scheme="light")
        p.locator("[data-mode=system]").click()
        go("studio/syntax", "iframe")
        frame.locator("#syntax").wait_for()
        p.emulate_media(color_scheme="dark")
        frame.locator("html[data-desk=dark]").wait_for(state="attached")
        p.emulate_media(color_scheme="light")
        frame.locator("html[data-desk=light]").wait_for(state="attached")
        assert not errors, errors
        print("OK", flush=True)
        browser.close()
    http.shutdown()


if __name__ == "__main__":
    check()
