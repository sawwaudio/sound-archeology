"""Run a local SSA server on port 8757, then python3 _build/test_instrument_ui.py."""
from shutil import which

from playwright.sync_api import sync_playwright


def test_instrument_ui():
    url = "http://127.0.0.1:8757/"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which("chromium"), args=["--mute-audio"])
        p = browser.new_page(viewport={"width":390, "height":844}, is_mobile=True,
                             has_touch=True, service_workers="block")
        p.set_default_timeout(6000)
        p.route("**/*", lambda r: r.continue_() if r.request.url.startswith(url) else r.abort())
        errors = []
        p.on("pageerror", lambda err: errors.append(str(err)))
        p.goto(url+"?lang=ja")

        def tap(sel):
            p.locator(sel).first.tap()

        tap("#workSearch")
        assert p.evaluate("document.activeElement.id === 'workSearch'")
        p.keyboard.insert_text("Debussy")
        p.wait_for_selector('#workResults button')
        assert "ドビュッシー" in p.locator("#workResults button").first.inner_text()
        p.keyboard.press("Escape")
        assert p.locator("#workOptions").is_hidden()
        tap("#workSearch")
        p.locator("#workSearch").fill("ジムノペディ 第2番")
        tap("#workResults button")
        p.wait_for_function("playing && original.title.includes('第2番')")
        assert p.locator("#composerSelect").input_value() == "Erik Satie"
        assert p.locator("#editionSelect").input_value() == str(p.evaluate("original.catalogue.id"))
        assert p.locator("#workOptions").is_hidden()
        tap("#dockStop")

        # Use the exact same fader as in Create; a keypress = one change.
        tap("#volumeToggle")
        p.keyboard.press("ArrowLeft")
        assert p.evaluate("masterMix.gain === .99 && $('masterGain').value === '99'")
        p.keyboard.press("Escape")
        assert p.locator("#quickMix").is_hidden()
        tap(".bottom [data-view=make]")
        assert p.evaluate("$('globalBox').offsetTop < $('orch').offsetTop && $('orch').offsetTop < $('dawLauncher').offsetTop")
        tap("#mixUndo")
        assert p.evaluate("masterMix.gain === 1 && $('quickGain').value === '100'")
        tempo = p.locator("#tempo")
        initial = tempo.input_value()
        rect = tempo.bounding_box()
        x,y=rect["x"]+20,rect["y"]+rect["height"]/2
        p.mouse.move(x,y)
        p.mouse.down()
        p.mouse.move(x+70,y,steps=12)
        p.mouse.up()
        assert tempo.input_value() != initial
        tap("#mixUndo")
        p.wait_for_timeout(180)
        assert p.evaluate("tempo") == int(initial)
        assert p.locator("#mixUndo").is_disabled()

        tap(".bottom [data-view=compare]")
        settings = p.evaluate("arrAllow")
        tap(".dir-presets button:last-child")
        preset = p.evaluate("arrAllow")
        assert settings != preset
        tap(".dir-groups .dir-chip")
        assert p.evaluate("arrAllow") != preset
        tap("#dirUndo")
        assert p.evaluate("arrAllow") == preset
        tap("#dirUndo")
        assert p.evaluate("arrAllow") == settings
        assert p.locator("#dirUndo").is_disabled()

        for w,h in [(320,568),(390,844),(430,932),(844,390),(820,1180),(1366,850)]:
            p.set_viewport_size({"width":w,"height":h})
            for view in ("listen","make","compare"):
                p.evaluate("id=>saView.show(id,true)",view)
                assert not p.evaluate("document.documentElement.scrollWidth > innerWidth")
                assert p.locator("#volumeToggle").bounding_box()["width"] >= 44
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    test_instrument_ui()
    print("SSA search, volume, undo and responsive controls passed")
