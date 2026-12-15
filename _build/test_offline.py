"""Isolated browser checks on the local app served at 127.0.0.1:8757."""
from shutil import which

from playwright.sync_api import sync_playwright


def test_offline():
    url = "http://127.0.0.1:8757/"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which("chromium"))
        context = browser.new_context()
        page = context.new_page()
        page.goto(url + "manifest.webmanifest")
        result = page.evaluate("""async () => {
            const keep = ['another-app', 'sound-archeology-v6', 'sound-archeology-v7'];
            for (const name of [...keep, 'sound-archeology-v5']) {
                const cache = await caches.open(name);
                await cache.put('./scores/example.json', new Response(name));
            }
            await navigator.serviceWorker.register('./sw.js');
            await navigator.serviceWorker.ready;
            if (!navigator.serviceWorker.controller) {
                await new Promise(resolve =>
                    navigator.serviceWorker.addEventListener('controllerchange', resolve, { once: true }));
            }
            return (await caches.keys()).sort();
        }""")
        assert result == ["another-app", "sound-archeology-v6", "sound-archeology-v7"], result
        context.set_offline(True)
        assert page.evaluate("fetch('./scores/example.json').then(r=>r.text())") == 'sound-archeology-v6'
        assert page.evaluate("fetch('./scores/missing.json').then(()=>false, ()=>true)")
        page.goto(url + "?lang=ja")
        assert page.locator("#openingPlay").count() == 1
        browser.close()


if __name__ == "__main__":
    test_offline()
    print("SSA offline startup, asset fallback and cache isolation passed")
