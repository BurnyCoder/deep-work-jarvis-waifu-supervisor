"""Verify the extension in disposable Chromium with the real Flask routes.

Run with the same Playwright version as scripts.walkthrough. Only the local
fixture is contacted. External pages are stubbed and Chromium evaluates the
packaged rules with its own match engine.
https://playwright.dev/python/docs/chrome-extensions
"""

from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import Error, expect, sync_playwright

from deepwork.config import CONFIRMATION_PHRASE
from scripts.walkthrough.session import DemoSession


EXTENSION = Path(__file__).resolve().parents[1] / "extension"


def verify_rules(worker):
    """Run real main-frame matches, with negative controls on each host."""
    # testMatchOutcome is available to unpacked extensions without browsing.
    # https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest#method-testMatchOutcome
    for path, expected in {
        "github.com/feed?filter=all": True,
        "github.com/dashboard-feed": True,
        "github.com/dashboard": False,
        "github.com/example/repo/pull/42": False,
        "huggingface.co/": True,
        "huggingface.co/posts?sort=recent": True,
        "huggingface.co/org/model": False,
        "huggingface.co/datasets/org/data": False,
        "cs.m.wikipedia.org/wiki/Praha": True,
        "commons.wikimedia.org/": False,
    }.items():
        matches = worker.evaluate(
            """async url => (await chrome.declarativeNetRequest.testMatchOutcome(
              {url, type: 'main_frame'})).matchedRules""", "https://" + path,
        )
        assert bool(matches) == expected, (path, matches)


def verify_navigation(browser):
    """A real navigation should stop at the extension, before even resolving DNS."""
    page = browser.new_page()
    for url in ("https://github.com/feed", "https://huggingface.co/", "https://en.wikipedia.org/"):
        try:
            page.goto(url)
        except Error as error:
            assert "ERR_BLOCKED_BY_CLIENT" in str(error), error
        else:
            raise AssertionError(f"Navigation was not blocked: {url}")
    page.close()


def main():
    """Test pairing on a random port, Start, grants, Disable and loss of Flask."""
    with TemporaryDirectory() as temporary, sync_playwright() as playwright:
        root = Path(temporary)
        session = DemoSession(root / "session")
        with playwright.chromium.launch_persistent_context(
            root / "profile", channel="chromium", headless=True,
            args=[f"--disable-extensions-except={EXTENSION}", f"--load-extension={EXTENSION}",
                  "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"],
        ) as browser:
            worker = (browser.service_workers or [browser.wait_for_event("serviceworker")])[0]
            dashboard = browser.new_page()
            connection = dashboard.locator("#feed-extension")
            page = browser.new_page()
            page.route("https://**/*", lambda route: route.fulfill(
                content_type="text/html", body="<title>Fixture</title><p>Work preserved</p>",
            ))
            paused = page.get_by_role("dialog", name="Page paused by Deep Work")
            with session.serve() as url:
                # This page was open before the first pairing, with no rules yet.
                page.goto("https://github.com/feed")
                dashboard.goto(url)
                expect(connection).to_have_attribute("data-connected", "true")
                expect(paused).to_be_hidden()

                def start():
                    dashboard.locator("#session-topic").fill("Read release notes")
                    dashboard.get_by_role("button", name="Start session", exact=True).click()
                    expect(connection).to_have_attribute("data-connected", "true")
                    expect(paused).to_be_visible()

                start()
                verify_rules(worker)
                verify_navigation(browser)
                page.keyboard.press("Escape")
                expect(paused).to_be_visible()
                # GitHub can change the active view without a document request.
                page.evaluate("history.pushState(null, '', '/example/repo')")
                expect(paused).to_be_hidden()
                page.evaluate("history.pushState(null, '', '/feed?filter=all')")
                expect(paused).to_be_visible()
                dashboard.locator("#goal-access-goal").fill("Check a release announcement")
                dashboard.locator("#goal-access-github_feed").check()
                dashboard.get_by_role("button", name="Start temporary access").click()
                expect(paused).to_be_hidden()
                expect(page.get_by_text("Work preserved")).to_be_visible()
                dashboard.locator("#disable-phrase").fill(CONFIRMATION_PHRASE)
                dashboard.get_by_role("button", name="Disable everything").click()
                expect(connection).to_have_attribute("data-connected", "true")
                assert worker.evaluate("chrome.declarativeNetRequest.getSessionRules()") == []
                start()

            # The worker must clear a stale policy even with no dashboard tab.
            dashboard.close()
            expect(paused).to_be_hidden(timeout=10000)
            assert worker.evaluate("chrome.declarativeNetRequest.getSessionRules()") == []
            print("Passed Chromium extension checks in a temporary profile.")


if __name__ == "__main__":
    main()
