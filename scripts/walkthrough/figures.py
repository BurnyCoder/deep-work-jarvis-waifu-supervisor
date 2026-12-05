"""Frame real dashboard crops and staged work examples at two README widths."""

import base64
import csv
import inspect
import logging
from io import BytesIO
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from PIL import Image


def split_on_commas(row):
    """Reproduce the reported importer bug."""
    return row.split(",")


def read_csv(row):
    """Read the same record using Python's standard CSV dialect."""
    return next(csv.reader([row]))


def csv_check():
    """Run both parsers so the code, returned fields and outcomes agree."""
    row = '"Rivera, Ana",42'
    expected = ["Rivera, Ana", "42"]
    runs = []
    for parser in (split_on_commas, read_csv):
        fields = parser(row)
        runs.append({
            "code": inspect.getsource(parser).split("return ", 1)[1].strip(),
            "fields": fields, "passed": fields == expected,
        })
    assert [run["passed"] for run in runs] == [False, True]
    return {"row": row, "expected": expected, "runs": runs}


def panel(page, title, *selectors):
    """Photograph the named controls where Flask and its dashboard JS rendered them."""
    crops = []
    for selector in selectors:
        control = page.locator(selector)
        # Locator screenshots retain the actual padding, colors and native widgets.
        # https://playwright.dev/python/docs/screenshots#element-screenshot
        image = control.screenshot(animations="disabled", caret="hide")
        crops.append({
            "src": "data:image/png;base64," + base64.b64encode(image).decode("ascii"),
            "width": round(control.bounding_box()["width"]),
        })
    return {"title": title, "kind": "dashboard", "crops": crops}


def pixels(page, selector):
    """Decode a native dashboard crop for the opening overview."""
    data = page.locator(selector).screenshot(animations="disabled")
    with Image.open(BytesIO(data)) as image:
        return image.convert("RGB")


class Figures:
    """Export the same controls side by side on desktop and stacked on phones."""

    def __init__(self, output):
        self.output = output
        self.scenes = {}

    def save(self, name, *panels):
        """Retain the photographed controls after this state is gone."""
        self.scenes[name] = panels
        logging.info("Captured %s", name)

    def render(self, page):
        """Reuse the tab after leaving the dashboard to assemble the two layouts."""
        page.goto("about:blank")
        template = Environment(loader=FileSystemLoader(Path(__file__).parent),
                               autoescape=True, undefined=StrictUndefined).get_template("figure.html")
        check = csv_check()
        for name, panels in self.scenes.items():
            page.set_content(template.render(panels=panels, csv=check))
            for suffix, width in [("", 840 if len(panels) > 1 else 428), ("-phone", 390)]:
                page.set_viewport_size({"width": width, "height": 800})
                page.locator("main").screenshot(path=self.output / f"{name}{suffix}.png")

    def overview(self, dashboard):
        """Keep the live heading, topic and metrics in the dashboard's native layout."""
        for suffix, width in [("", 1060), ("-phone", 390)]:
            dashboard.set_viewport_size({"width": width, "height": 800})
            metrics = ".metric-grid" if not suffix else ".metric-card:has(#evaluation-count)"
            strips = [pixels(dashboard, selector) for selector in
                      ("#live-dashboard > .section-heading", ".hero-card", metrics)]
            # Keep the cover compact on phones. The cards retain their native layout and type.
            inset = 24
            if not suffix:
                latest = pixels(dashboard, ".verdict-card[data-latest=true]")
                conditions = pixels(dashboard, "[aria-labelledby=conditions-heading]")
                row = Image.new("RGB", (strips[0].width, max(latest.height, conditions.height)), "#0a0c10")
                row.paste(latest, (inset, 0))
                row.paste(conditions, (row.width - conditions.width, 0))
                strips.append(row)
            cover = Image.new("RGB", (max(x.width for x in strips) + 2 * inset,
                                      sum(x.height for x in strips) + (len(strips) + 1) * inset), "#0a0c10")
            top = inset
            for strip in strips:
                cover.paste(strip, (inset, top))
                top += strip.height + inset
            cover.save(self.output / f"live-session{suffix}.png")
        logging.info("Captured live-session")
