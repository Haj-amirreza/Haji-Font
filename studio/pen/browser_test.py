"""Run without a server. Intercept the single document and reject other requests."""

import os
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


def test(br):
    p = br.new_page(
        viewport={"width": 390, "height": 864},
        has_touch=True,
        is_mobile=True,
        accept_downloads=True,
    )
    p.set_default_timeout(45000)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)[:250]))
    p.on(
        "console",
        lambda msg: (
            print("console", msg.text[:180], flush=True)
            if msg.type == "error"
            else None
        ),
    )
    url = "https://desk.test/"

    def intercept(route):
        if route.request.url == url:
            route.fulfill(
                path="offline/Haji-Desk.html", content_type="text/html; charset=utf-8"
            )
        else:
            errors.append(route.request.url[:100])
            route.abort()

    p.route("**/*", intercept)
    p.context.set_offline(True)
    p.goto(url, timeout=150000)

    def go(view, sel):
        p.evaluate("arg=>location.hash=arg", view)
        p.wait_for_selector(sel)
        p.wait_for_timeout(280)
        check(view)

    def check(view):
        assert not errors, errors
        assert p.evaluate("document.body.scrollWidth <= innerWidth"), view
        print("OK", view, flush=True)

    def capture(name):
        if os.environ.get("SNAP"):
            p.wait_for_timeout(780)
            p.screenshot(path="docs/pen/" + name + ".png")

    def dock(view):
        p.locator('#dock [href="#' + view + '"]').tap()
        p.wait_for_selector('#dock [href="#' + view + '"][aria-current]')

    p.wait_for_selector(".spot")
    assert p.locator("#dock a").count() == 4
    capture("home")
    assert p.locator(".spot a").count() == 3
    assert p.locator(".chosen article").count() == 9
    assert p.locator(".featured").nth(1).locator("article").count() == 12
    assert not p.locator('use[href="#i-arrow-up-left"],.featured small').count()
    p.locator(".featured .icon").first.tap()
    assert p.locator(".spot").is_visible()
    p.locator(".featured .icon").first.tap()
    p.locator('.chosen a[href="#font/IranBlock"]').press("Enter")
    p.wait_for_selector("#spec")
    assert "راهنمای ایران" in p.locator(".signGuide").inner_text()
    p.locator(".signGuide summary").tap()
    assert "HajiIranBlockV2-Black.woff2" in p.locator(".signGuide pre").inner_text()
    assert p.evaluate("""() => library.items.length===80 && library.items.every(f=>{
      const el=document.createElement('div')
      el.innerHTML=FontGuide(f)
      const css=el.querySelector('pre').textContent
      return el.querySelector('h2').textContent.includes(f.name) &&
        Object.entries(f.files).some(([w,path])=>css.includes(path) && css.includes('font-weight: '+w+';'))
    })""")
    check("80 font guides")
    assert p.locator(".cutText").count() == 2
    p.fill(".typeCuts", "رویای من")
    assert p.locator(".cutText").all_text_contents() == ["رویای من"] * 2
    p.locator("[data-cut='600']").tap()
    p.wait_for_function(
        """()=>[...document.querySelectorAll('.cutText')].every(n=>n.style.fontFamily)"""
    )
    assert (
        len(
            set(
                p.locator(".cutText").evaluate_all(
                    "els=>els.map(n=>n.style.fontFamily)"
                )
            )
        )
        == 2
    )
    p.locator(".knob").press("End")
    assert p.locator(".knob").get_attribute("aria-valuenow") == "96"
    p.locator(".knob").press("ArrowLeft")
    assert p.locator(".knob").get_attribute("aria-valuenow") == "95"
    p.locator(".resetCuts").tap()
    with p.expect_download() as older:
        p.locator("[data-id=IranBlock].takeCut").tap()
    assert (
        older.value.path().read_bytes()
        == Path("docs/letterforms/Haji-IranBlock.zip").read_bytes()
    )
    p.fill("#spec", "pelas")
    p.locator("#spell [data-word=please]").tap()
    assert p.locator("#samples .sample").first.text_content() == "please"
    p.locator("#spell button").tap()
    assert p.input_value("#spec") == "pelas"
    with p.expect_download() as kit:
        p.locator("[data-id=IranBlockV2]").first.tap()
    assert (
        kit.value.path().read_bytes()
        == Path("docs/orbits/Haji-IranBlockV2.zip").read_bytes()
    )
    p.locator('a[href="#studio/maker/IranBlock"]').tap()
    p.wait_for_selector("iframe")
    p.frame_locator("iframe").locator('#face option[value="DeskIranBlock"]').wait_for(
        state="attached"
    )
    assert p.frame_locator("iframe").locator("#face").input_value() == "DeskIranBlock"
    go("font/Mahoor", ".machine")
    p.locator(".drawing summary").tap()
    assert p.locator(".plan circle").count() == 3
    p.locator("[data-cut='700']").tap()
    assert "۷۰۰" in p.locator(".plan").inner_text()
    with p.expect_download() as small:
        p.locator("[data-id=MahoorSmall]").tap()
    assert (
        small.value.path().read_bytes()
        == Path("docs/orbits/Haji-MahoorSmall.zip").read_bytes()
    )
    go("studio/maze", "#mazeBoard")
    initial = p.locator("#mazeBoard").screenshot()
    p.keyboard.press("ArrowRight")
    assert p.input_value("#track") == "d"
    assert initial != p.locator("#mazeBoard").screenshot()
    p.locator("#backStep").tap()
    assert initial == p.locator("#mazeBoard").screenshot()
    p.fill("#track", "ddssaasssswwddssddwwddwwaawwdd")
    assert initial != p.locator("#mazeBoard").screenshot()
    with p.expect_download() as kit:
        p.locator("[data-id=Maze]").tap()
    assert (
        kit.value.path().read_bytes()
        == Path("docs/letterforms/Haji-Maze.zip").read_bytes()
    )
    dock("home")
    with p.expect_download() as file:
        p.locator("[data-act=install]").tap()
    assert (
        file.value.path().read_bytes() == Path("docs/desk/Haji-Focus.zip").read_bytes()
    )
    dock("explore")
    assert p.locator(".work").count() == 11
    p.locator("#view-code input").fill("const test = 42;")
    p.locator("#view-code select").first.select_option("Kadr")
    p.locator("#view-code select").last.select_option("400")
    p.wait_for_function(
        """()=>document.querySelector('#view-code .live').dataset.font.includes('KadrFocus-Regular')"""
    )
    p.locator("#view-code .mark button").tap()
    dock("saved")
    p.wait_for_selector("[data-row=Kadr]")
    dock("explore")
    assert p.locator("#view-code input").input_value() == "const test = 42;"
    assert p.locator("#view-code select").first.input_value() == "Kadr"
    dock("saved")
    p.reload(timeout=150000)
    p.wait_for_selector("[data-row=Kadr]")
    check("favorite survives reload")
    dock("studio")
    go("studio/type", "#typo")
    p.locator("[data-word=please]").tap()
    assert p.input_value("#typo") == "please"
    p.locator("#backword").tap()
    assert p.input_value("#typo") == "pelas"
    p.locator("#faTry").tap()
    p.locator("[data-word=سلام]").tap()
    assert p.input_value("#typo") == "سلام"
    p.locator("#typo").fill("")
    for k in "loeh":
        p.keyboard.down(k)
    for k in "loeh":
        p.keyboard.up(k)
    assert p.locator("[data-word=hello]").count() == 1
    go("studio/hand", "#hint")
    p.locator("#hint").scroll_into_view_if_needed()
    box = p.locator("#hint").bounding_box()
    for i, (x, y) in enumerate([(0.6, 0.1), (0.2, 0.6), (0.8, 0.6)]):
        p.mouse.move(box["x"] + x * box["width"], box["y"] + y * box["height"], steps=8)
        if i == 0:
            p.mouse.down()
    p.mouse.up()
    p.locator("#fitHand").tap()
    p.wait_for_function(
        "()=>document.getElementById('handState').innerText.includes('شماره')"
    )
    with p.expect_download() as dl:
        p.locator("#handSave").tap()
    assert dl.value.path().read_bytes().startswith(b"\x89PNG")
    assert "4" in p.inner_text("#savedSigns")
    with p.expect_download() as dl:
        p.locator("#makeInk").tap()
    payload = dl.value.path().read_bytes()
    assert payload[:4] == bytes.fromhex("00010000")
    out = Path("build/letterforms/handwritten.ttf")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(payload)
    p.locator("#handText").fill("گل")
    assert p.locator("#handSave").is_disabled()
    go("studio/movie", "video")
    p.wait_for_function("()=>document.querySelector('video').duration>10")
    for route, selector in [
        ("maker", "#art"),
        ("editor", "#words"),
        ("syntax", "#syntax"),
        ("atlas", "#allAtlas"),
        ("doodle", "#ink-canvas"),
        ("arcade", "#cabinet"),
        ("classic", "#art"),
        ("archive", "article"),
    ]:
        go("studio/" + route, "iframe")
        frame = p.frame_locator("iframe")
        frame.locator(selector).first.wait_for(state="visible")
        if route == "archive":
            frame.locator(".show").first.click()
            frame.locator("article img").first.wait_for()
        check("embedded " + route)
    go("studio/help", "#guideIndex")
    go("studio/markup", "#mdView")
    assert p.locator("#mdView").text_content() == p.input_value("#rawMD")
    assert p.locator("#mdView bdi").evaluate_all(
        "lines=>lines.map(e=>getComputedStyle(e).direction)"
    ) == ["rtl", "rtl", "rtl", "ltr"]
    p.evaluate("document.fonts.ready")
    english = p.locator("#mdView bdi").last.screenshot()
    p.locator("#caltMD").uncheck()
    assert english != p.locator("#mdView bdi").last.screenshot()
    p.locator("#caltMD").check()
    p.fill("#rawMD", "**سلام**")
    p.evaluate("document.fonts.ready")
    assert p.evaluate("document.fonts.check('30px Markup')")
    before = p.locator("#mdView").screenshot()
    p.locator("#caltMD").uncheck()
    assert before != p.locator("#mdView").screenshot()
    assert p.locator("#mdView").text_content() == "**سلام**"
    with p.expect_download() as kit:
        p.locator("[data-id=Markup]").tap()
    assert (
        kit.value.path().read_bytes()
        == Path("docs/letterforms/Haji-Markup.zip").read_bytes()
    )
    go("controls", "#inkTheme")
    p.locator("#inkTheme").check()
    for _ in range(2):
        p.locator("#theme").tap()
        p.wait_for_timeout(720)
    p.locator("#inkTheme").uncheck()
    go("reader", "#reading")
    p.locator("[data-mode=dark]").tap()
    p.locator("#strong").tap()
    p.locator("#readfont").select_option("Kadr")
    p.locator("#readsize").fill("4")
    assert p.locator("html").get_attribute("class") == "dark"
    assert p.locator("#reading").evaluate("e=>e.style.fontSize") == "26px"
    p.emulate_media(reduced_motion="reduce")
    dock("explore")
    assert (
        p.locator("#dock").evaluate(
            "e=>getComputedStyle(e,'::before').transitionDuration"
        )
        == "0s"
    )
    for w in [320, 375, 430, 768, 1280, 1440]:
        p.set_viewport_size({"width": w, "height": 864})
        p.wait_for_timeout(300)
        assert p.locator("#dock").evaluate("""e=>{
          const r=e.getBoundingClientRect(),pill=getComputedStyle(e,"::before")
          const dx=new DOMMatrix(pill.transform).m41
          return Math.abs(r.x+r.width/2-innerWidth/2)<1 && Math.abs(dx+parseFloat(pill.width))<1
        }""")
        check("explore " + str(w))
        if w == 1280:
            capture("explore")
    dock("home")
    p.locator("#theme").click()
    p.emulate_media(reduced_motion="no-preference")
    capture("desktop")
    check("all tests")
    p.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=shutil.which("chromium"),
            args=["--enable-unsafe-swiftshader"],
        )
        test(browser)
        browser.close()
