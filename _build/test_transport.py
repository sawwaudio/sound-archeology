"""Playback regression. Run against python3 -m http.server 8757 --bind 127.0.0.1."""
from shutil import which
from playwright.sync_api import sync_playwright


def test_transport():
    url = "http://127.0.0.1:8757/"
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=which("chromium"), args=["--mute-audio"])
        p = b.new_page(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, service_workers="block")
        p.set_default_timeout(6000)
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.route("**/*", lambda r: r.continue_() if r.request.url.startswith(url) else r.abort())
        p.add_init_script("""if (navigator.mediaSession) {
          window.mediaActions = {};
          navigator.mediaSession.setActionHandler = (key, fn) => { mediaActions[key] = fn; };
        }""")
        p.goto(url + "?lang=ja")
        play = p.locator("#dockPlay")
        stop = p.locator("#dockStop")
        opening = p.locator("#openingPlay")
        state = p.locator("#dockState")
        assert opening.inner_text() == "聴く"
        play.tap()
        p.wait_for_function("playing && transportBeat()*60/tempo > 3")
        play.tap()
        p.wait_for_function("document.getElementById('dockState').textContent.includes('再開')")
        beat = p.evaluate("transportPaused().beat")
        p.wait_for_timeout(2000)
        assert p.evaluate("transportPaused().beat") == beat
        assert p.evaluate("!playing && !oscillators.length && !audioTicks.length")
        assert "0:03" in state.inner_text()
        assert "最初から聴く" in opening.inner_text()
        play.tap()
        p.wait_for_function("playing && transportBeat() > 0")
        assert abs(p.evaluate("transportBeat()") - beat) < .3
        play.tap()
        saved = p.evaluate("transportPaused().beat")
        p.evaluate("saTempo(120, true)")
        play.tap()
        p.wait_for_function("playing")
        assert abs(p.evaluate("transportBeat()") - saved) < .4
        opening.tap()
        p.wait_for_function("playing && transportBeat() < 1")
        stop.tap()
        p.wait_for_function("!playing && !transportPaused() && document.getElementById('dockState').textContent.includes('停止中')")
        assert p.evaluate("!oscillators.length && !audioTicks.length")
        # A held voice restarts only once and runs for its remaining duration.
        p.evaluate("""async () => {
          window.priorExpression = expression.amount;
          expression.amount = 0;
          await play(false, {start: 0, end: 6, label: 'Sustain',
            voices: [{notes: [{t:0, d:5, m:60}]}]});
        }""")
        p.wait_for_function("transportBeat() > 0.5")
        play.tap()
        saved = p.evaluate("transportPaused().beat")
        play.tap()
        p.wait_for_function("playing")
        durations = p.evaluate("lastPlayPlan.events().map(e=>e[2] * tempo / 60)")
        assert len(durations) == 1 and abs(durations[0] - (5 - saved)) < .001
        stop.tap()
        p.evaluate("expression.amount = priorExpression")
        # A manual arrangement keeps its identity while paused.
        p.evaluate("""async () => {
          await play(true);
          arrangeNow('next');
        }""")
        p.wait_for_function("liveArrangement().n === 1 && transportBeat() > 0.2")
        play.tap()
        arrangement = p.evaluate("liveArrangement()")
        assert arrangement["n"] == 1 and arrangement["label"]
        play.tap()
        p.wait_for_function("playing")
        assert p.evaluate("liveArrangement()") == arrangement
        stop.tap()
        # Pause in a loop while another occurrence is already queued.
        p.evaluate("play(false, {start: 1, end: 3, label: 'TEST'})")
        p.wait_for_function("liveSegments().length > 1 && transportBeat() > 1.3")
        play.tap()
        pause = p.evaluate("transportPaused()")
        assert pause["from"] == 1 and pause["end"] == 3
        play.tap()
        p.wait_for_function("playing")
        assert abs(p.evaluate("liveSegments()[0].from") - pause["beat"]) < 1e-6
        assert p.evaluate("transportSpan()") == {"from": 1, "end": 3}
        if p.evaluate("!!window.mediaActions"):
            p.evaluate("mediaActions.pause()")
            assert p.evaluate("!!transportPaused()")
            p.evaluate("mediaActions.play()")
            p.wait_for_function("playing")
            p.evaluate("mediaActions.pause(); mediaActions.stop()")
            assert p.evaluate("!transportPaused()")
        stop.tap()
        # A late resume promise must not undo stop or start two streams.
        p.evaluate("""async () => {
          await play(true);
          const button = document.getElementById('dockPlay');
          button.click(); button.click(); button.click(); document.getElementById('dockStop').click();
        }""")
        p.wait_for_timeout(350)
        assert p.evaluate("!playing && !oscillators.length && !transportPaused()")
        play.tap()
        p.wait_for_function("playing")
        play.tap()
        for lang in ("en", "fr", "es", "pt", "de", "ko", "zh", "ja"):
            p.evaluate("l=>__i18n.set(l)", lang)
            p.wait_for_timeout(80)
            if lang != "ja":
                assert "再開" not in state.inner_text()
                assert "再開" not in play.get_attribute("aria-label")
                assert "最初" not in opening.inner_text()
        p.locator('.shelf-card[data-id="1778"]').tap()
        p.wait_for_function("playing && original.catalogue.id === 1778")
        assert p.evaluate("!transportPaused() && transportBeat() < 1")
        stop.tap()
        assert not errors, errors
        b.close()


if __name__ == "__main__":
    test_transport()
