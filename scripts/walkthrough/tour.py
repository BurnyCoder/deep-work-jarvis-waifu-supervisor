"""Turn the checked-in walkthrough screenshots into one looping README tour GIF.

Global context: `python -m scripts.walkthrough` photographs the real dashboard
and writes desktop/phone PNGs to `docs/assets/walkthrough/`. This module only
re-frames those finished desktop PNGs, so it needs Pillow (an app dependency)
and no browser. The walkthrough command calls it last; it also runs alone:

    uv run python -m scripts.walkthrough.tour
"""

import logging
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
WALKTHROUGH = ROOT / "docs" / "assets" / "walkthrough"
TOUR = ROOT / "docs" / "assets" / "overview" / "session-tour.gif"

# Story order and captions follow the README walkthrough headings; the second
# frame is the minute-10 cover image that opens the README.
SCENES = (
    ("start-session", "Start: name the task, pick a preset, allow Discord"),
    ("live-session", "Ten minutes in: two checks credited as productive"),
    ("csv-progress", "Progress: the failing CSV check now passes"),
    ("off-track", "Detour: the Discord chat drifts to weekend bowling"),
    ("correct-verdict", "Correction: reading the CSV spec was productive"),
    ("request-access", "Ask for ten minutes of YouTube for one goal"),
    ("active-goal", "The grant counts down while monitoring continues"),
    ("take-break", "Social break: monitoring pauses, the grant is suspended"),
    ("agent-watcher", "Agentic mode: a busy agent opens websites until idle"),
    ("finish-session", "End the session with the confirmation phrase"),
)
WIDTH, HEIGHT, BAR, PAD = 1000, 680, 64, 20
INK, PAPER = "#141821", "#e8eee9"          # the walkthrough figure colors
FRAME_MS = 3600                            # long enough to read one caption


def font(size, bold=False):
    """Use Windows Segoe UI when present, else Pillow's scalable default font."""
    # truetype() resolves names in the Windows fonts folder; load_default(size)
    # returns a scalable FreeType font in Pillow >= 10.1:
    # https://pillow.readthedocs.io/en/stable/reference/ImageFont.html#PIL.ImageFont.load_default
    try:
        return ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)
    except OSError:
        return ImageFont.load_default(size)


def frame(index, name, caption):
    """Fit one screenshot under a numbered caption bar without distorting it."""
    canvas = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, WIDTH, BAR), fill=INK)
    draw.text((PAD, BAR // 2), f"{index}/{len(SCENES)}  {caption}", font=font(26, bold=True),
              fill="white", anchor="lm")    # "lm" = left-middle text anchor
    draw.text((WIDTH - PAD, HEIGHT - 6), "Staged task · scripted verdicts · real dashboard",
              font=font(15), fill="#526057", anchor="rd")
    with Image.open(WALKTHROUGH / f"{name}.png") as shot:
        shot = shot.convert("RGB")
        # thumbnail() shrinks in place and preserves aspect ratio:
        # https://pillow.readthedocs.io/en/stable/reference/Image.html#PIL.Image.Image.thumbnail
        shot.thumbnail((WIDTH - 2 * PAD, HEIGHT - BAR - 2 * PAD - 12), Image.Resampling.LANCZOS)
        canvas.paste(shot, ((WIDTH - shot.width) // 2, BAR + PAD))
    # One adaptive palette per frame without dithering keeps flat UI colors crisp:
    # https://pillow.readthedocs.io/en/stable/reference/Image.html#PIL.Image.Image.quantize
    return canvas.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def build_tour(output=TOUR):
    """Write the looping GIF and return its path."""
    frames = [frame(i, name, caption) for i, (name, caption) in enumerate(SCENES, start=1)]
    output.parent.mkdir(parents=True, exist_ok=True)
    # save_all/append_images write every frame; loop=0 repeats forever:
    # https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html#gif-saving
    frames[0].save(output, save_all=True, append_images=frames[1:], duration=FRAME_MS,
                   loop=0, optimize=True)
    logging.info("Wrote %d-frame tour to %s", len(frames), output)
    return output


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    build_tour()
