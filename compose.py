"""Lay out the 29 November 2026 front page and render assets/entry.png.

The page is built from the generated hero illustration in assets/: a
masthead and date line, the illustration as a banner, one lead story
across the full width, and three shorter stories in columns below it.
Everything is drawn with Pillow; re-running this file rebuilds the same PNG byte for byte."""

import pathlib

from PIL import Image as _Image
from PIL import ImageDraw as _Draw
from PIL import ImageFont as _Font

ROOT = pathlib.Path(__file__).resolve().parent
ART = ROOT / "assets"
HERO = "media-generation-news-20261129-hero-0-8422d4e3-f33e-4651-9b0b-b134bc63545c.webp"
TARGET = ART / "entry.png"

SIZE = (1024, 1024)
LIMIT = 1_048_576
EDGE = 44
PAPER = (244, 239, 228)
INK = (24, 24, 26)
RED = (178, 34, 34)
TEXT = (52, 50, 46)
GREY = (96, 92, 84)

DEJAVU = "/usr/share/fonts/truetype/dejavu"
SERIF = DEJAVU + "/DejaVuSerif-Bold.ttf"
SERIF_PLAIN = DEJAVU + "/DejaVuSerif.ttf"
SANS = DEJAVU + "/DejaVuSans.ttf"
SANS_BOLD = DEJAVU + "/DejaVuSans-Bold.ttf"

LEAD = ("SPAIN",
        "Spain votes in snap election",
        "38.7 million Spaniards vote today after prime minister Sánchez "
        "called a snap poll when his minority government failed to pass "
        "emergency housing measures. Polls favour the conservative "
        "People's Party.")

COLUMNS = [
    ("TAIWAN",
     "KMT wins Taiwan's local elections",
     "The opposition KMT takes 11 of 22 mayor and county posts, and "
     "voters back the nuclear referendum by 62% to 38%, ending the "
     "island's nuclear phase-out."),
    ("THE GULF",
     "Two more tankers hit mines off Hormuz",
     "Iran's Revolutionary Guards say two more tankers exploded "
     "after hitting mines near Oman's Khasab port."),
    ("AFGHANISTAN",
     "School blast kills 10, wounds 110",
     "An explosion at a mining-explosives depot beside a school in "
     "Asadabad, Kunar -- most of the victims children.")]

CAPTION = "Ballots at home, fire at sea: Spain votes as tankers burn off Hormuz"
TICKER = "Also: Trump urged Putin to halt action in Europe  •  UK pensions cyber attack confirmed  •  M5.0 quake shakes LA"


def typeface(path, size):
    return _Font.truetype(path, size)


def wrap(text, font, width, canvas):
    """Split text into lines no wider than width, measured on canvas."""
    words = text.split()
    lines = []
    line = ""
    for word in words:
        trial = f"{line} {word}".strip()
        fits = canvas.textlength(trial, font=font) <= width or not line
        if fits:
            line = trial
        if not fits:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return list(lines)


def put_story(canvas, x, top, width, story, head_size, body_size):
    """Draw one story at x, top: red tag, serif headline, sans body, and return the y just below it."""
    tag_font = typeface(SANS_BOLD, 18 if width < 400 else 20)
    head_font = typeface(SERIF, head_size)
    body_font = typeface(SANS, body_size)
    canvas.text((x, top), story[0], font=tag_font, fill=RED)
    y = top + 28
    for line in wrap(story[1], head_font, width, canvas):
        canvas.text((x, y), line, font=head_font, fill=INK)
        y += head_size + 6
    y += 2
    for line in wrap(story[2], body_font, width, canvas):
        canvas.text((x, y), line, font=body_font, fill=TEXT)
        y += body_size + 4
    return int(y)


def put_banner(page, canvas):
    """Crop the hero art to a wide banner under the masthead."""
    hero = _Image.open(ART / HERO).convert("RGB")
    wide, tall = hero.size
    want = 936 / 280
    if wide / tall > want:
        cut = int(tall * want)
        hero = hero.crop(((wide - cut) // 2, 0, (wide + cut) // 2, tall))
    if wide / tall <= want:
        cut = int(wide / want)
        hero = hero.crop((0, (tall - cut) // 2, wide, (tall + cut) // 2))
    hero = hero.resize((936, 280), _Image.LANCZOS)
    page.paste(hero, (EDGE, 162))
    canvas.rectangle([EDGE, 162, 980, 442], outline=INK, width=3)
    canvas.text((512, 452), CAPTION, font=typeface(SERIF_PLAIN, 24), fill=GREY, anchor="ma")


def build():
    page = _Image.new("RGB", SIZE, PAPER)
    canvas = _Draw.Draw(page)
    canvas.text((512, 24), "THE WORLD IN ONE PAGE", font=typeface(SERIF, 60), fill=INK, anchor="ma")
    canvas.text((512, 98), "SUNDAY 29 NOVEMBER 2026", font=typeface(SANS_BOLD, 28), fill=RED, anchor="ma")
    canvas.line([(EDGE, 140), (980, 140)], fill=INK, width=4)
    canvas.line([(EDGE, 148), (980, 148)], fill=INK, width=1)
    put_banner(page, canvas)
    canvas.line([(EDGE, 486), (980, 486)], fill=INK, width=2)
    put_story(canvas, EDGE, 500, 936, LEAD, 32, 21)
    canvas.line([(EDGE, 656), (980, 656)], fill=GREY, width=1)
    for i, story in enumerate(COLUMNS):
        put_story(canvas, EDGE + i * 324, 672, 288, story, 24, 19)
    canvas.line([(EDGE, 962), (980, 962)], fill=INK, width=2)
    canvas.text((512, 974), TICKER, font=typeface(SANS, 16), fill=GREY, anchor="ma")
    page.save(TARGET, "PNG", optimize=True)
    size = TARGET.stat().st_size
    print(f"wrote {TARGET} ({SIZE[0]}x{SIZE[1]}, {size} bytes)")
    if size > LIMIT:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB limit")


_MAIN = __name__ == "__main__"
if _MAIN:
    build()
