#!/usr/bin/env python3
"""Build the 29 November 2026 front page from the hero illustration.

Takes the generated hero artwork in assets/, crops it to a banner, and sets
a newspaper front page with PIL: masthead, date line, four stories in two
columns, and a footer ticker. Writes assets/entry.png at 1024x1024 and under
1 MiB. Running it again rebuilds the same file.
"""

import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE, "assets")
HERO_FILE = (
    "media-generation-news-20261129-hero-0-8422d4e3-f33e-4651-9b0b-b134bc63545c.webp"
)
OUT_FILE = os.path.join(ASSET_DIR, "entry.png")

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 48
CREAM = (244, 239, 228)
SOOT = (24, 24, 26)
CRIMSON = (178, 34, 34)
BODY_INK = (52, 50, 46)
FADED = (96, 92, 84)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
FONTS = {
    "headline": (os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf"), 30),
    "masthead": (os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf"), 64),
    "caption": (os.path.join(FONT_DIR, "DejaVuSerif.ttf"), 26),
    "dateline": (os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 30),
    "kicker": (os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 20),
    "body": (os.path.join(FONT_DIR, "DejaVuSans.ttf"), 21),
    "ticker": (os.path.join(FONT_DIR, "DejaVuSans.ttf"), 17),
}

# (kicker, headline, body) for the four stories, in reading order.
STORIES = [
    (
        "SPAIN",
        "Spain votes in snap election",
        "38.7 million Spaniards vote today after PM Sanchez called a snap "
        "poll when his minority government failed to pass emergency "
        "housing measures. Polls favour the conservative People's Party.",
    ),
    (
        "TAIWAN",
        "KMT wins Taiwan's local elections",
        "The opposition KMT takes 11 of 22 mayor and county posts, and "
        "voters back the nuclear referendum by 62% to 38%, ending the "
        "island's nuclear phase-out.",
    ),
    (
        "THE GULF",
        "Two more tankers hit mines off Hormuz",
        "Iran's Revolutionary Guards say two more tankers exploded after "
        "hitting mines near Oman's Khasab port.",
    ),
    (
        "AFGHANISTAN",
        "School blast kills 10, wounds 110",
        "An explosion at a mining-explosives depot beside a school in "
        "Asadabad, Kunar -- most of the victims children.",
    ),
]

CAPTION = "Ballots at home, fire at sea: Spain votes as tankers burn off Hormuz"
TICKER = (
    "Also: Trump urged Putin to halt action in Europe"
    "  •  UK pensions cyber attack confirmed"
    "  •  M5.0 quake shakes LA"
)


def load_font(kind, size=None):
    path, default_size = FONTS[kind]
    return ImageFont.truetype(path, default_size if size is None else size)


def fit_lines(draw, text, font, max_width):
    """Greedy word wrap of one paragraph to the given pixel width."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def story_block(draw, x, top, width, kicker, headline, body):
    """Draw one story: red kicker, serif headline, sans body. Returns the
    y coordinate just below the block."""
    draw.text((x, top), kicker, font=load_font("kicker"), fill=CRIMSON)
    y = top + 30
    for line in fit_lines(draw, headline, load_font("headline"), width):
        draw.text((x, y), line, font=load_font("headline"), fill=SOOT)
        y += 34
    y += 4
    for line in fit_lines(draw, body, load_font("body"), width):
        draw.text((x, y), line, font=load_font("body"), fill=BODY_INK)
        y += 23
    return y


def hero_banner(page, draw):
    """Crop the hero artwork to a 928x300 banner and paste it under the
    masthead, with a caption line beneath."""
    hero_path = os.path.join(ASSET_DIR, HERO_FILE)
    if not os.path.isfile(hero_path):
        raise SystemExit("hero artwork missing: " + hero_path)
    hero = Image.open(hero_path).convert("RGB")
    hw, hh = hero.size
    ratio = 928 / 300
    if hw / hh > ratio:
        cut = int(hh * ratio)
        hero = hero.crop(((hw - cut) // 2, 0, (hw + cut) // 2, hh))
    else:
        cut = int(hw / ratio)
        hero = hero.crop((0, (hh - cut) // 2, hw, (hh + cut) // 2))
    hero = hero.resize((928, 300), Image.LANCZOS)
    page.paste(hero, (MARGIN, 176))
    draw.rectangle([MARGIN, 176, 976, 476], outline=SOOT, width=3)
    draw.text((512, 490), CAPTION, font=load_font("caption"),
              fill=FADED, anchor="ma")


def build_page():
    page = Image.new("RGB", (PAGE_W, PAGE_H), CREAM)
    draw = ImageDraw.Draw(page)

    draw.text((512, 28), "THE WORLD IN ONE PAGE",
              font=load_font("masthead"), fill=SOOT, anchor="ma")
    draw.text((512, 104), "SUNDAY 29 NOVEMBER 2026",
              font=load_font("dateline"), fill=CRIMSON, anchor="ma")
    draw.line([(MARGIN, 152), (976, 152)], fill=SOOT, width=4)
    draw.line([(MARGIN, 160), (976, 160)], fill=SOOT, width=1)

    hero_banner(page, draw)

    # Two columns of two stories each.
    col_w = 436
    col_x = [MARGIN, 536]
    draw.line([(MARGIN, 534), (976, 534)], fill=SOOT, width=2)
    for row, top in enumerate((550, 786)):
        for col in range(2):
            story_block(draw, col_x[col], top, col_w, *STORIES[row * 2 + col])
    draw.line([(512, 550), (512, 766)], fill=FADED, width=1)
    draw.line([(MARGIN, 780), (976, 780)], fill=FADED, width=1)

    draw.line([(MARGIN, 966), (976, 966)], fill=SOOT, width=2)
    draw.text((512, 978), TICKER, font=load_font("ticker"),
              fill=FADED, anchor="ma")

    page.save(OUT_FILE, "PNG", optimize=True)
    size = os.path.getsize(OUT_FILE)
    print(f"wrote {OUT_FILE} ({PAGE_W}x{PAGE_H}, {size} bytes)")
    if size > 1_048_576:
        raise SystemExit("entry.png is over the 1 MiB limit")


if __name__ == "__main__":
    build_page()
