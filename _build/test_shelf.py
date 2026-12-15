"""Run with python3 _build/test_shelf.py after starting python3 -m http.server 8757 --bind 127.0.0.1."""
from shutil import which

from playwright.sync_api import sync_playwright


def test_shelf():
    url = "http://127.0.0.1:8757/"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which("chromium"))
        p = browser.new_page(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.route("**/*", lambda route: route.continue_() if route.request.url.startswith(url) else route.abort())
        p.goto(url + "?lang=ja")

        def tap(selector):
            p.locator(selector).first.tap()

        def history():
            return p.evaluate("JSON.parse(localStorage.getItem('sa-history-v1') || '[]')")

        assert not history()
        tap("#favoriteWork")
        p.reload()
        tap("#savedShelf")
        assert p.locator(".shelf-card").count() == 1
        tap(".shelf-card")
        p.wait_for_function("playing && original.catalogue.id === 37")
        assert history() == [37]
        tap("#dockStop")

        # Losing a network request must never start the previous score.
        tap("#shelfTitle")
        quartet = '.shelf-card[data-id="204281562"]'
        p.route("**/scores/**", lambda route: route.abort(), times=1)
        tap(quartet)
        p.wait_for_function("document.querySelector('#shelfStatus').textContent.includes('再生できません')")
        assert not p.evaluate("playing") and history() == [37]

        # Interleave the selection of a second work with a delayed score fetch.
        p.evaluate("""() => {
          const load = loadLazyScore;
          loadLazyScore = async item => {
            await new Promise(resolve => { window.releaseFetch = resolve; });
            loadLazyScore = load;
            await load(item);
            window.loaded = true;
          };
        }""")
        tap(quartet)
        tap('.shelf-card[data-id="1778"]')
        p.wait_for_function("playing && original.catalogue.id === 1778")
        p.evaluate("releaseFetch()")
        p.wait_for_function("window.loaded")
        assert history() == [1778, 37]
        assert p.evaluate("original.catalogue.id") == 1778
        tap("#recentShelf")
        tap('.shelf-card[data-id="37"]')
        p.wait_for_function("playing && original.catalogue.id === 37")
        assert history() == [37, 1778]
        tap("#dockStop")

        p.once("dialog", lambda d: d.accept())
        tap("#clearRecent")
        assert history() == []
        tap("#savedShelf")
        assert p.locator(".shelf-card").count() == 1
        tap("#favoriteWork")
        assert p.locator(".shelf-empty").is_visible()
        for lang in ("ja", "en", "es", "pt", "de", "fr", "ko", "zh"):
            p.evaluate("lang => __i18n.set(lang)", lang)
            assert not p.evaluate("document.documentElement.scrollWidth > innerWidth")
        tap("#axlPreviewBtn")
        assert p.evaluate("""() => document.querySelector('#axlPreview').getBoundingClientRect().bottom
                                  < document.querySelector('nav.dock').getBoundingClientRect().top""")
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    test_shelf()
    print("SSA shelf and preview passed")
