"""Offline smoke tests for the three text games and ten sandboxed frames."""

import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright


def test_arcade():
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            executable_path=shutil.which("chromium"),
            args=[
                "--enable-unsafe-swiftshader",
                "--use-gl=angle",
                "--use-angle=swiftshader",
            ],
        )
        for width in (1170, 375):
            p = br.new_page(
                viewport=dict(width=width, height=870), has_touch=width < 600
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
            p.set_content(Path("offline/Haji-Arcade.html").read_text())
            p.set_default_timeout(10000)
            p.evaluate("document.fonts.ready")
            for i in range(13):
                if width > 600:
                    p.locator("aside button").nth(i).click()
                else:
                    p.select_option("#pick", str(i))
                assert p.evaluate("document.body.scrollWidth <= innerWidth")
                if i < 3:
                    before = p.locator("#board").screenshot()
                    p.locator("#moves").press("End")
                    p.keyboard.type(["wd", "2a", "night"][i])
                    assert before != p.locator("#board").screenshot()
                    p.locator("#again").click()
                    assert before == p.locator("#board").screenshot()
                    continue
                fl = p.frame_locator("#game")
                c = fl.locator("canvas").first
                c.wait_for()
                target = fl.locator("#btn-launch") if i == 12 else c
                (target.tap if width < 600 else target.click)(force=i != 12)
                p.wait_for_timeout(450 if i == 12 else 275)
                assert c.bounding_box()["width"] > 80
                assert not errors, (i, errors)
            p.close()
            print(width, "13 games, restart, frames, offline OK", flush=True)
        br.close()


if __name__ == "__main__":
    test_arcade()
