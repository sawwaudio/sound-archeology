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
        assert "皇帝" in p.locator("#shelfStatus b").inner_text()
        p.evaluate("__i18n.set('en')")
        assert p.locator("#shelfRetry").inner_text() == "Retry"
        p.evaluate("__i18n.set('ja')")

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
        # A failed fetch offers a direct retry of the same edition.
        p.reload()
        p.route("**/scores/**", lambda route: route.abort(), times=1)
        tap(quartet)
        p.wait_for_selector("#shelfRetry")
        assert not history()
        tap("#shelfRetry")
        p.wait_for_function("playing && original.catalogue.id === 204281562")
        assert history() == [204281562] and not p.locator("#shelfRetry").count()
        tap("#dockStop")

        # Put 12 different real performances after a favorite. The 13th
        # leaves history only. Changing language does not select another song.
        tap('.shelf-card[data-id="37"]')
        p.wait_for_function("playing && original.catalogue.id === 37")
        tap("#favoriteWork")
        tap("#dockStop")
        ids = p.evaluate("searchableEditions.filter(e=>e.score && e.id!==37).slice(0,12).map(e=>e.id)")
        assert len(ids) == 12
        for key in ids:
            p.evaluate("id=>playLibraryPiece(searchableEditions.find(e=>e.id===id))", key)
            p.wait_for_function("id=>playing && original.catalogue.id===id", arg=key)
            p.evaluate("stop()")
        assert history() == ids[::-1]
        for locale in ("en", "fr", "ja"):
            p.evaluate("lang=>__i18n.set(lang)", locale)
            assert p.evaluate("original.catalogue.id") == ids[-1]
        p.reload()
        tap("#savedShelf")
        tap('.shelf-card[data-id="37"]')
        p.wait_for_function("playing && original.catalogue.id === 37")
        assert history() == [37] + ids[:0:-1]
        tap("#dockStop")
        tap("#axlPreviewBtn")
        assert p.evaluate("""() => document.querySelector('#axlPreview').getBoundingClientRect().bottom
                                  < document.querySelector('nav.dock').getBoundingClientRect().top""")
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    test_shelf()
    print("SSA shelf and preview passed")
