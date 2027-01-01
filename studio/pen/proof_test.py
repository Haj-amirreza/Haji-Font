"""Load every weight in the offline proof, switch a cut, and reset all cards."""

import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright


def test_proof():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        p = browser.new_page(
            viewport={"width": 375, "height": 846}, has_touch=True, is_mobile=True
        )
        p.context.set_offline(True)
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.on(
            "request",
            lambda r: errors.append(r.url[:100]) if r.url.startswith("http") else None,
        )
        p.set_content(Path("docs/letterforms/Haji-12.html").read_text())
        assert p.locator("article").count() == 12
        assert (
            p.evaluate(
                "async()=> (await Promise.all([...document.fonts].map(f=>f.load()))).length"
            )
            == 48
        )
        assert p.locator("article details").count() == 12
        p.locator("article summary").first.tap()
        assert "TTF" in p.locator("article details").first.inner_text()
        p.locator("select").first.select_option("600")
        assert (
            p.locator("p").first.evaluate("p=>getComputedStyle(p).fontWeight") == "600"
        )
        p.locator("#copy").fill("پژوهشگر، خانهٔ ما ۰۷۸ • Code")
        assert len(set(p.locator("p").all_text_contents())) == 1
        for w in (320, 375, 430, 768, 1280):
            p.set_viewport_size({"width": w, "height": 846})
            assert p.evaluate("document.body.scrollWidth <= innerWidth")
        p.locator("button").tap()
        p.wait_for_function("document.querySelector('p').textContent.includes('دیگه')")
        assert (
            p.locator("p").first.evaluate("p=>getComputedStyle(p).fontWeight") == "900"
        )
        p.set_viewport_size({"width": 375, "height": 846})
        Path("build/letterforms").mkdir(exist_ok=True, parents=True)
        p.screenshot(path="build/letterforms/quick.png")
        assert not errors, errors
        browser.close()
        print("12 families, 48 loaded faces, text, weight, offline, reset OK")


if __name__ == "__main__":
    test_proof()
