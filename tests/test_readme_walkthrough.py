"""Verify that the checked-in walkthrough can be read from any GitHub branch."""

import re
from html.parser import HTMLParser
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets" / "walkthrough"


class Picture(HTMLParser):
    """Read the real fallback and narrow-screen source from a README picture."""

    def handle_starttag(self, tag, attrs):
        if tag in {"source", "img"}:
            self.elements[tag] = dict(attrs)

    def __init__(self, markup):
        super().__init__()
        self.elements = {}
        self.feed(markup)


def test_walkthrough_pictures_are_visible_and_load_at_both_widths():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    visible = re.sub(r"<details\b.*?</details>", "", readme, flags=re.S | re.I)
    pictures = [markup for markup in re.findall(r"<picture>.*?</picture>", visible, flags=re.S)
                if "docs/assets/walkthrough/" in markup]
    assert pictures, "The session walkthrough needs visible inline pictures."
    referenced = set()
    for markup in pictures:
        elements = Picture(markup).elements
        image, source = elements["img"], elements["source"]
        assert image["alt"].strip() and "max-width" in source["media"]
        for path in (image["src"], source["srcset"]):
            file = ROOT / path
            assert file.parent == ASSETS
            with Image.open(file) as graphic:
                assert graphic.format == "PNG"
                graphic.verify()
            referenced.add(file)
    assert referenced == set(ASSETS.glob("*.png"))
