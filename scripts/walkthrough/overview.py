"""Render the README's one-image summaries: an X-sized card and a conference-style poster.

Global context: the README opens with these images. Each is an HTML page
(`overview.html`) photographed in the same Edge build as the walkthrough.
Configuration values and counts are read from code, never typed into the template:
cadence, window size, and model come from `.env.example` through the app's
own `load_config()`, and the group count comes from the access catalog.
Result statements are qualitative and cite the dated report they summarize.

    uv run --locked --with playwright==1.65.3 python -m scripts.walkthrough.overview
"""

import base64
import logging
from pathlib import Path

from dotenv import dotenv_values
from jinja2 import Environment, FileSystemLoader, StrictUndefined

from deepwork.access_policy import access_options
from deepwork.config import load_config


ROOT = Path(__file__).resolve().parents[2]
WALKTHROUGH = ROOT / "docs" / "assets" / "walkthrough"
OVERVIEW = ROOT / "docs" / "assets" / "overview"

# name: (CSS width, CSS height, device scale factor).
# X card: Ayrshare's X media guidelines recommend 16:9 and 1200 x 675 px for one image
# (third-party; X's help center gives no single size). The 1200 x 675 layout is
# exported at 4/3 density (1600 x 900 px) so text stays sharp after scaling:
# https://www.ayrshare.com/docs/media-guidelines/x-twitter
# Poster: NeurIPS 2026 main-conference posters are 140 cm W x 90 cm H landscape (14:9):
# https://neurips.cc/Conferences/2026/PosterInstructions
LAYOUTS = {"x-card": (1200, 675, 4 / 3), "poster": (1400, 900, 2)}
SHOTS = ("csv-progress", "off-track", "correct-verdict", "agent-watcher")


def facts():
    """Read every number shown on the images from the app's configuration sources."""
    # load_config() is the same parser main.py applies to .env; .env.example holds defaults.
    cfg = load_config(dotenv_values(ROOT / ".env.example"))
    return {
        "capture_min": cfg.capture_interval_s // 60,
        "window": cfg.progress_window_captures,
        "kill_s": cfg.kill_interval_s,
        "agent_s": cfg.agent_check_interval_s,
        "model": cfg.vision_model,
        "groups": len(access_options()),
    }


def shots():
    """Embed the checked-in walkthrough screenshots as data URIs."""
    return {name: "data:image/png;base64," + base64.b64encode((WALKTHROUGH / f"{name}.png").read_bytes()).decode()
            for name in SHOTS}


def render_overview(browser, output=OVERVIEW):
    """Photograph both layouts at their export sizes and return the written paths."""
    template = Environment(loader=FileSystemLoader(Path(__file__).parent),
                           autoescape=True, undefined=StrictUndefined).get_template("overview.html")
    data, images = facts(), shots()
    output.mkdir(parents=True, exist_ok=True)
    written = []
    for name, (width, height, scale) in LAYOUTS.items():
        # device_scale_factor multiplies CSS pixels into exported pixels:
        # https://playwright.dev/python/docs/api/class-browser#browser-new-context
        context = browser.new_context(viewport={"width": width, "height": height},
                                      device_scale_factor=scale, locale="en-US", reduced_motion="reduce")
        page = context.new_page()
        page.set_content(template.render(layout=name, facts=data, shots=images))
        path = output / f"{name}.png"
        page.screenshot(path=path, animations="disabled")
        context.close()
        written.append(path)
        logging.info("Wrote %s", path)
    return written


def main():
    """Render without re-running the dashboard walkthrough."""
    from playwright.sync_api import sync_playwright
    from . import edge

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    with sync_playwright() as playwright, edge.launch(playwright) as browser:
        render_overview(browser)


if __name__ == "__main__":
    main()
