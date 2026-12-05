"""Reproduce the README photographs using Edge and the actual Flask forms."""

import logging
import os
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from deepwork.config import CONFIRMATION_PHRASE
from .figures import Figures, panel
from .session import DemoSession, GOAL, PRESET, TOPIC


ASSETS = Path(__file__).resolve().parents[2] / "docs" / "assets" / "walkthrough"
LATEST = ".verdict-card[data-latest=true]"
AGENT_ROW = ".condition-list > div:has(#agent-state)"


class Walkthrough:
    """Drive the same UI a reader will see and cross-check each scene with /status."""

    def __init__(self, page, session, figures, url):
        self.page, self.session, self.figures, self.url = page, session, figures, url
        self.at(0)
        page.goto(url)
        self.ready()

    def at(self, minute):
        self.session.at(self.page, minute)

    def ready(self):
        """Wait for the first successful JSON poll, including after a redirect."""
        expect(self.page.locator("#connection-status")).to_have_attribute("data-state", "live")

    def status(self):
        response = self.page.request.get(self.url + "status")
        assert response.ok, response.status
        return response.json()

    def refresh(self):
        """Poll freshly injected monitor/watcher observations through the real page."""
        self.page.reload()
        self.ready()

    def submit(self, label):
        """Exercise native validation, the POST, its redirect, and live rendering."""
        with self.page.expect_response(lambda r: r.request.method == "POST") as action:
            self.page.get_by_role("button", name=label, exact=True).click()
        assert action.value.status == 302, (label, action.value.status)
        self.ready()
        self.page.mouse.move(0, 0)

    def evidence(self):
        """Expand the actual details control on the current, correctable verdict."""
        card = self.page.locator(LATEST)
        card.get_by_text("What the monitor saw", exact=True).click()
        expect(card.locator("details")).to_have_attribute("open", "")

    def start_and_review(self):
        """Start the CSV task, compare the code and chat examples, and correct the spec reading."""
        p, f = self.page, self.figures
        p.locator("#session-topic").fill(TOPIC)
        p.locator("#session-project").select_option(PRESET)
        p.locator("#task-access-discord").check()
        f.save("start-session",
               panel(p, "Task and saved preset", ".field:has(#session-topic)", ".field:has(#session-project)"),
               panel(p, "Access for the bug report", 'label[for="task-access-discord"]', 'form[action="/start"] button[type=submit]'))
        self.submit("Start session")
        status = self.status()
        assert status["mode"] == "on" and status["topic"] == TOPIC
        assert status["work_access"]["allowed_groups"] == ["discord", "telegram"]

        self.at(5)
        self.session.verdict(True, "Good start. The quoted-name check is open on the failing input.",
                             'The test expects two fields from the record "Rivera, Ana",42.')
        self.at(10)
        self.session.verdict(True, "Nice fix. The quoted name now stays in one field and the same check passes.",
                             "The first check returned three fields. After the switch to csv.reader it returns two.")
        self.refresh()
        status = self.status()
        assert status["monitoring_active"] and len(status["evaluation_history"]) == 2
        expect(p.locator("#productive-streak")).to_have_text(f'{status["productive_streak_min"]} min')
        f.overview(p)
        self.evidence()
        f.save("csv-progress", {"title": "Work screen · regression check", "kind": "csv"},
               panel(p, "Deep Work · latest evaluation", LATEST))

        self.at(15)
        self.session.verdict(False, "The bowling conversation has drifted away from the importer bug.",
                             "Discord is open to #weekend-plans. The messages discuss Saturday bowling.")
        self.refresh()
        assert self.status()["last_verdict"]["productive"] is False
        self.evidence()
        f.save("off-track", {"title": "Work screen · staged conversation", "kind": "chat"},
               panel(p, "Deep Work · latest evaluation", LATEST))

        self.at(20)
        self.session.verdict(False, "The editor is out of view and I don't see work on the importer.",
                             "RFC 4180 is open at the rule about fields containing commas.")
        self.refresh()
        original = self.status()["last_verdict"]
        self.evidence()
        before = panel(p, "Reading the CSV specification", LATEST)
        self.submit("Actually productive")
        corrected = self.status()["last_verdict"]
        assert corrected["verdict_id"] == original["verdict_id"]
        assert corrected["productive"] and not corrected["model_productive"]
        assert corrected["reason"] == original["reason"] and corrected["correction_revision"] == 1
        expect(p.locator(LATEST)).to_contain_text("Corrected by you")
        self.evidence()
        f.save("correct-verdict", before, panel(p, "After the user's correction", LATEST))

    def access_and_break(self):
        """Open YouTube for one goal, suspend it for a social break, and resume."""
        p, f = self.page, self.figures
        self.at(21)
        p.locator("#goal-access-goal").fill(GOAL)
        p.locator("#goal-access-duration-mode").select_option("timed")
        p.locator("#goal-access-minutes").fill("10")
        p.locator("#goal-access-youtube").check()
        f.save("request-access",
               panel(p, "Define the temporary goal", ".field:has(#goal-access-goal)", ".field:has(#goal-access-duration-mode)"),
               panel(p, "Choose its duration and access", "#goal-access-minutes-field", 'label[for="goal-access-youtube"]', "#goal-access-submit"))
        self.submit("Start temporary access")
        self.at(22)
        self.refresh()
        status = self.status()
        grant = status["goal_access"]
        assert grant["goal"] == GOAL and grant["allowed_groups"] == ["youtube"]
        assert grant["remaining_s"] == 9 * 60 and status["monitoring_active"]
        f.save("active-goal", panel(p, "One minute into the grant", ".goal-access-card .panel-heading", "#goal-access-active"))

        self.at(23)
        p.locator("#break-purpose").fill("Catch up on Reddit")
        p.locator("#break-minutes").fill("5")
        p.locator("#break-kind").select_option("social_media")
        p.locator("#break-access-reddit").check()
        request = panel(p, "Request a social break", ".field:has(#break-purpose)", ".field:has(#break-minutes)",
                        ".field:has(#break-kind)", 'label[for="break-access-reddit"]', 'form[action="/break"] button')
        self.submit("Start break")
        on_break = self.status()
        assert on_break["mode"] == "break" and not on_break["monitoring_active"]
        assert on_break["goal_access"]["suspended"] and on_break["break"]["allowed_groups"] == ["reddit"]
        assert on_break["social_minutes_remaining"] == status["social_minutes_remaining"] - 5
        f.save("take-break", request,
               panel(p, "While the break is active", ".hero-facts div:has(#monitoring-status)",
                     ".metric-card:has(#social-remaining)", "#goal-access-state", "#goal-access-timing", "#stop-break-form"))
        self.at(25)
        self.submit("Stop break and resume work")
        resumed = self.status()
        assert resumed["monitoring_active"] and not resumed["goal_access"]["suspended"]
        assert resumed["social_minutes_remaining"] == status["social_minutes_remaining"] - 2
        self.submit("Goal complete — stop access")
        assert self.status()["goal_access"] is None

    def watch_and_finish(self):
        """Compare policy on the same agent task, then disable and inspect the history."""
        p, f = self.page, self.figures
        self.at(26)
        p.locator("#agentic-enabled").check()
        self.submit("Apply setting")
        self.session.watcher(True)
        self.refresh()
        busy = self.status()
        assert busy["agent_busy"] and not busy["monitoring_active"]
        assert busy["enforcement"]["blocked_domain_count"] == 0
        while_busy = panel(p, "Coding agent at work", AGENT_ROW, ".enforcement-grid")
        self.at(27)
        self.session.watcher(False)
        self.refresh()
        idle = self.status()
        assert not idle["agent_busy"] and idle["monitoring_active"]
        assert idle["enforcement"]["blocked_domain_count"] > 0
        targets = idle["enforcement"]["target_process_count"]
        assert targets == busy["enforcement"]["target_process_count"] and targets > 0
        f.save("agent-watcher", while_busy, panel(p, "Watcher reports idle", AGENT_ROW, ".enforcement-grid"))

        self.at(28)
        p.locator("#disable-phrase").fill(CONFIRMATION_PHRASE)
        confirm = panel(p, "End this session", ".danger-card")
        self.submit("Disable everything")
        off = self.status()
        assert off["mode"] == "off" and not off["monitoring_active"]
        assert off["evaluation_history"] == idle["evaluation_history"]
        expect(p.locator("#history-total")).to_contain_text(str(len(off["evaluation_history"])))
        f.save("finish-session", confirm,
               panel(p, "History after Disable", "#live-dashboard > .section-heading", ".hero-facts div:has(#monitoring-status)",
                     ".history-panel .panel-heading", f"{LATEST} .verdict-header", f"{LATEST} .verdict-correction"))
        # A restore remains available in OFF and still applies only to the same latest item.
        self.submit("Restore model verdict")
        restored = self.status()["last_verdict"]
        assert restored["productive"] == restored["model_productive"] and restored["correction_revision"] == 2


def main():
    """Build in a temporary directory, then publish the complete set of PNGs."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    # Playwright's channel can also use per-user Edge. Check machine-wide Windows installs first.
    # https://playwright.dev/python/docs/browsers#google-chrome--microsoft-edge
    edge_paths = (Path(os.environ[key]) / "Microsoft/Edge/Application/msedge.exe"
                  for key in ("ProgramFiles(x86)", "ProgramFiles") if key in os.environ)
    edge = next((path for path in edge_paths if path.is_file()), None)
    with TemporaryDirectory() as temporary, sync_playwright() as playwright:
        root = Path(temporary)
        session = DemoSession(root / "session")
        output = root / "figures"
        output.mkdir()
        with session.serve() as url, playwright.chromium.launch(
            channel="msedge", executable_path=edge, args=["--disable-gpu", "--renderer-process-limit=1"],
        ) as browser:
            context = browser.new_context(viewport={"width": 390, "height": 800}, device_scale_factor=1.5,
                                          locale="en-US", timezone_id="UTC", reduced_motion="reduce")
            page = context.new_page()
            figures = Figures(output)
            walkthrough = Walkthrough(page, session, figures, url)
            walkthrough.start_and_review()
            walkthrough.access_and_break()
            walkthrough.watch_and_finish()
            figures.render(page)
            context.close()
        ASSETS.mkdir(parents=True, exist_ok=True)
        for file in sorted(output.glob("*.png")):
            copyfile(file, ASSETS / file.name)
        logging.info("Wrote %d walkthrough images to %s", len(list(output.glob("*.png"))), ASSETS)


if __name__ == "__main__":
    main()
