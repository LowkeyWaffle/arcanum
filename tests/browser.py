"""Local regression checks in ephemeral Chromium profiles. Run with Python 3.10+."""
import json
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

HTML = Path(__file__).resolve().parents[1].joinpath("index.html").read_bytes()
URL = "http://127.0.0.1:8765/"
SLOT = {"cat":"mages", "round":1, "score":12, "t":1700000000000, "next":"<b>Test Mage</b>"}


def check(browser, mobile):
    page = browser.new_page(viewport={"width":390 if mobile else 960, "height":740},
                            has_touch=mobile, is_mobile=mobile)
    errors, external = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))

    def serve(route):
        if route.request.url == URL:
            route.fulfill(body=HTML, content_type="text/html")
        else:
            external.append(route.request.url)
            route.abort()

    page.route("**/*", serve)
    slots = {"auto":dict(SLOT, cat="synergy", round=120), "s1":SLOT, "s2":dict(SLOT, round=-1), "s3":dict(SLOT, cat="unknown")}
    page.add_init_script("""
      localStorage.setItem('arcanum.v1.saves', JSON.stringify(%s));
      localStorage.setItem('arcanum.v1.opts', '{"fov":120,"fps":"no","sens":1.4}');
    """ % json.dumps(slots))
    page.goto(URL)
    assert not errors, errors
    page.locator("#menuSavesBody .slot").first.wait_for(state="attached", timeout=10000)
    assert page.locator("#warnOk").is_visible()
    assert page.locator("#start").evaluate("el => el.inert")
    page.locator("#gentleStart").check()
    page.locator("#warnOk").click()
    assert page.locator(".cat-card[role=button]").count() == 14
    assert page.locator("#resumeGame").is_visible()
    assert page.locator("#start").evaluate("e => e.scrollWidth <= e.clientWidth")
    page.locator("#menuTabs .menu-tab").nth(1).press("Enter")
    assert page.locator("#menuSpellbook").is_visible()
    page.locator("#menuTabs .menu-tab").last.press("Space")
    assert page.locator("#menuSaves").is_visible()
    assert page.locator("#menuSavesBody [data-o=shake]").input_value() == "0.2"
    assert page.locator("#warnGate").count() == 0
    menu = page.locator("#menuSavesBody")
    assert menu.locator(".slot").count() == 4
    assert menu.locator('[data-a="load"]:enabled').count() == 2
    assert "Synergy Waves" in menu.text_content()
    assert "<b>Test Mage</b>" in menu.text_content()
    assert menu.locator('[data-o="fov"]').input_value() == "100"
    assert menu.locator('[data-o="sens"]').input_value() == "1.4"
    assert not menu.locator('[data-o="fps"]').is_checked()
    controls = page.locator(".opt-wrap [data-o]")
    assert controls.count() == 18
    assert controls.evaluate_all("els => els.every(el => el.labels.length === 1)")
    menu.locator('[data-a="comfort"]').dispatch_event("click")
    assert page.evaluate("JSON.parse(localStorage.getItem('arcanum.v1.opts')).flash") == 0.2
    page.evaluate("void (Storage.prototype.setItem = () => {throw new Error('Storage unavailable')})")
    menu.locator('[data-a="resetopts"]').dispatch_event("click")
    assert "Storage unavailable" in menu.locator(".save-note").text_content()
    # Start from the menu, save into an empty slot during a write failure,
    # then ensure the in-memory copy wins over the older on-disk snapshot.
    menu.locator('[data-a="load"][data-id="s1"]').dispatch_event("click")
    save = menu.locator('[data-a="save"][data-id="s3"]')
    assert save.is_enabled()
    save.dispatch_event("click")
    load = menu.locator('[data-a="load"][data-id="s3"]')
    assert load.is_enabled()
    assert page.evaluate("JSON.parse(localStorage.getItem('arcanum.v1.saves')).s3.cat") == "unknown"
    page.on("dialog", lambda dialog: dialog.accept())
    load.dispatch_event("click")
    assert "Cannot reload" in menu.locator(".save-msg").text_content()
    assert not external and not errors, (external, errors)
    page.close()
    print("PASS", "touch" if mobile else "desktop", "warning, slots, labels, options, storage fallback, offline load")


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"),
                                     args=["--enable-unsafe-swiftshader"])
        for mobile in (False, True):
            check(browser, mobile)
        browser.close()
