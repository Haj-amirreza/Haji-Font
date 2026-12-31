"""Run from the root with Playwright, Chromium and the offline build."""

from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright


def test_studio():
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=shutil.which("chromium"))
        for width in (1280, 375):
            p = br.new_page(
                viewport=dict(width=width, height=890), has_touch=width < 600
            )
            p.context.set_offline(True)
            errors = []
            p.on("pageerror", lambda err: errors.append(str(err)))
            p.on(
                "request",
                lambda r: (
                    errors.append(r.url[:100]) if r.url.startswith("http") else None
                ),
            )
            p.set_content(Path("offline/Haji-Next.html").read_text())
            p.set_default_timeout(10000)
            p.wait_for_function(
                "document.querySelector('#labMeasure').textContent.length>0"
            )

            def click(selector):
                el = p.locator(selector).first
                (el.tap if width < 600 else el.click)()

            def fits():
                assert p.evaluate("document.body.scrollWidth <= innerWidth")
                small = p.evaluate(
                    """[...document.querySelectorAll('button,a,input,select')].filter(e=>e.offsetWidth&& (e.offsetWidth<44||e.offsetHeight<44)).map(e=>[e.id||e.className,e.offsetWidth,e.offsetHeight])"""
                )
                assert not small, small

            fits()
            for lang in ("en", "ar", "fa"):
                click("[data-lang=" + lang + "]")
                assert p.get_attribute("#newLine", "lang") == lang
            click("#night")
            assert "night" in p.get_attribute("#comparison", "class")
            p.locator("#ls").press("Home")
            assert p.input_value("#ls") == "11"
            p.locator("#tRead").press("End")
            assert p.locator("#syntax").is_visible()
            assert "انتساب" in p.inner_text("#lint")
            p.fill("#codeDraft", 'if (a === 1) return "a";')
            assert p.text_content("#lexed") == p.input_value("#codeDraft")
            fits()
            click("#tCopy")
            draft = p.input_value("#editText")
            click("#hints button")
            assert draft != p.input_value("#editText")
            click("#editBack")
            assert draft == p.input_value("#editText")
            fits()
            click("#tAtlas")
            assert p.locator("#atlasCards button").count() == 55
            fits()
            click("#atlasCards button")
            assert p.locator("#atlasCuts button").count() == 4
            click("#atlasCuts button")
            assert p.input_value("#face") == "Atlas01"
            assert p.get_attribute("#ttf", "download").endswith(".woff2")
            click("#tRead")
            if width > 600:
                assert (
                    p.evaluate(
                        """async()=>{let n=0;for(let f of families)for(let w of Object.keys(f.files)){await font(f,w);n++}return n}"""
                    )
                    == 314
                )
                for target, magic in [
                    ("#labSave", b"\x89PNG"),
                    ("#labDl", b"wOF2"),
                    (".download", b"PK"),
                    (".license-list", b"Next"),
                ]:
                    with p.expect_download() as dl:
                        click(target)
                    assert dl.value.path().read_bytes().startswith(magic)
                for i in range(12):
                    p.evaluate(f"chooseUse({i})")
                    p.wait_for_function(
                        f'sceneState?.face===family.id+weight && project==={i} && sceneState.text===document.querySelector("#copy").value'
                    )
                    if i == 10:
                        p.select_option("#face", "NextCode")
                        with p.expect_download() as dl:
                            click("#css")
                        assert "format('woff2')" in dl.value.path().read_text()
                    if i == 7:
                        assert p.pdf(
                            prefer_css_page_size=True, print_background=True
                        ).startswith(b"%PDF")
                p.evaluate("chooseUse(0)")
                p.fill("#copy", "من مي روم به دريا !")
                click("#proof")
                assert p.input_value("#editText") == p.input_value("#copy")
                click("#editSend")
                for fmt in ["png", "alpha", "movie"]:
                    p.select_option("#format", fmt)
                    with p.expect_download(timeout=30000) as dl:
                        click("#save")
                    assert dl.value.path().stat().st_size > 1000
                p.evaluate("chooseUse(6)")
                p.set_input_files("#photo", "docs/typo/04.jpg")
                p.wait_for_function("sceneState?.photo!=null")
                click("#remove")
                p.wait_for_function("sceneState?.photo===null")
                click("#plain")
                assert p.locator("#styleBox").is_hidden()
                for dev in [320, 375, 768, 1024, 1280, 1360]:
                    p.set_viewport_size(dict(width=dev, height=830))
                    fits()
            assert not errors, errors
            print(width, "Offline lab and editor OK", flush=True)
            p.close()
        br.close()


if __name__ == "__main__":
    test_studio()
