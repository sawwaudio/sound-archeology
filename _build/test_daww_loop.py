"""Start python3 -m http.server 8757 --bind 127.0.0.1 in the repo, then run this script."""
from math import isclose
from shutil import which

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8757/"


def test_daww_loop():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which("chromium"))
        page = browser.new_page(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(URL) else r.abort())
        page.goto(URL + "?lang=ja")
        run = page.evaluate
        run("__daw.open()")
        # Use real piano samples trimmed to fractional beat boundaries. Count
        # scheduled playback of the first clip without substituting the audio.
        run("""async () => {
            const d = __daw;
            await d.add({t:'inst',id:'piano-36'},0,1);
            await d.add({t:'inst',id:'piano-42'},1,3);
            d.state().clips[0].len=.2273;
            d.state().clips[1].len=.4137;
            d.select([d.state().clips[0].id]);
            window.starts=0;
            const start=AudioBufferSourceNode.prototype.start;
            AudioBufferSourceNode.prototype.start=function(...args) {
              if(Math.abs(args[2]-.2273)<1e-5) window.starts++;
              return start.apply(this,args)
            };
        }""")
        loop = page.locator("#dawLoopSelection")
        assert loop.inner_text() == "⟲ 選択をループ"
        assert loop.bounding_box()["height"] >= 44
        assert page.locator("#dawMultiPick").bounding_box()["height"] >= 44
        loop.tap()
        assert run("__daw.active()")
        page.wait_for_function("window.starts >= 5", timeout=5000)
        assert 1 <= run("__daw.pos()") < 1 + .2273 / .6
        assert page.locator("#dawLoopRange").inner_text() == "⟲ 0:00.60 – 0:00.83"
        assert run("__daw.state().clips.every(c=>!c.loop)")
        # Disabling after several passes continues at the audible position.
        before, after = run("""() => {const b=__daw.pos();document.getElementById('dawLoopSelection').click();return [b,__daw.pos()]}""")
        assert abs(before - after) < .1
        run("__daw.stop()")
        page.tap("#dawMultiPick")
        page.tap("#dawCanvas", position={"x": 119, "y": 122})
        assert "+1" in page.locator(".dawSelectionInfo strong").inner_text()
        loop.tap()
        selected = run("__daw.state().loop")
        assert selected["on"] and selected["a"] == 1 and isclose(selected["b"], 3 + .4137 / .6)
        assert run("__daw.state().clips.map(c=>c.start)") == [1, 3]
        run("__daw.stop()")
        page.tap("#dawUndo")
        assert not run("__daw.state().loop.on")
        page.tap("#dawCanvas", position={"x": 42, "y": 57})
        page.tap("#dawRedo", timeout=3000)
        assert run("__daw.state().loop") == selected
        run("__daw.save()")
        page.reload()
        run("__daw.open()")
        assert run("__daw.state().loop") == selected
        run("__i18n.set('en')")
        page.set_viewport_size({"width": 1280, "height": 850})
        page.wait_for_function("document.getElementById('dawCanvas').clientWidth>500")
        run("__daw.select([__daw.state().clips[1].id])")
        assert loop.inner_text() == "⟲ Loop selection"
        page.keyboard.press("Shift+L")
        assert run("__daw.active() && __daw.state().loop.a===3")
        page.keyboard.press("l")
        assert not run("__daw.state().loop.on")
        # Live seek on the ruler and an empty lane must reschedule audio.
        canvas = page.locator("#dawCanvas")
        for x, y, beat in [(180, 20, 5), (72, 182, 2)]:
            canvas.click(position={"x": x, "y": y})
            assert run("__daw.active()") and abs(run("__daw.pos()") - beat) < .3
        page.keyboard.press("Home")
        assert abs(run("__daw.pos()")) < .3
        run("__daw.stop()")
        previous = run("__daw.state().loop")
        rect = canvas.bounding_box()
        for cancel in (True, False):
            page.mouse.move(rect["x"] + 72, rect["y"] + 6)
            page.mouse.down()
            page.mouse.move(rect["x"] + 144, rect["y"] + 6)
            assert run("__daw.state().loop") == previous
            if cancel:
                canvas.dispatch_event("pointercancel", {"pointerId": 1})
            page.mouse.up()
            if cancel:
                assert run("__daw.state().loop") == previous
        assert run("__daw.state().loop") == {"on": True, "a": 2, "b": 4}
        run("__daw.undo()")
        assert run("__daw.state().loop") == previous
        assert not errors, errors
        browser.close()
        print("SSA DAWW: mobile loop, fractional audio, multi-select, undo, reload, live seek and ruler OK")


if __name__ == "__main__":
    test_daww_loop()
