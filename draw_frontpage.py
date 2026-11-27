#!/usr/bin/env python3
"""Draw the front page for news-image-20261127.

Deterministic: no timestamps, no randomness, no network. Running this
script twice produces byte-identical entry.png.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
INK = (17, 17, 17)
PAPER = (250, 245, 233)
BAND = (238, 228, 204)
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def load(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, path, sizes, max_w, max_lines):
    for size in sizes:
        fnt = load(path, size)
        lines = wrap(draw, text, fnt, max_w)
        if len(lines) <= max_lines:
            return fnt, lines
    fnt = load(path, sizes[-1])
    return fnt, wrap(draw, text, fnt, max_w)[:max_lines]


def fit_width(draw, text, path, size, max_w):
    while size > 10:
        fnt = load(path, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 2
    return load(path, 10)


def centre(draw, y, text, fnt, fill=INK):
    w = draw.textlength(text, font=fnt)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=fill)


# --- pictograms (simple PIL shapes, ink on the panel band) ---

def pic_drone(d, cx, cy):
    d.ellipse([cx - 45, cy - 10, cx + 45, cy + 10], fill=INK)
    for sx, sy in ((-70, -24), (70, -24), (-70, 24), (70, 24)):
        d.line([cx - 34, cy, cx + sx, cy + sy], fill=INK, width=5)
        d.ellipse([cx + sx - 22, cy + sy - 4, cx + sx + 22, cy + sy + 4], fill=INK)
    d.line([cx - 84, cy - 30, cx - 58, cy - 30], fill=INK, width=4)
    d.line([cx - 84, cy - 18, cx - 64, cy - 18], fill=INK, width=4)


def pic_scale(d, cx, cy):
    d.line([cx, cy - 34, cx, cy + 34], fill=INK, width=5)
    d.line([cx - 54, cy - 30, cx + 54, cy - 30], fill=INK, width=5)
    d.line([cx - 22, cy + 34, cx + 22, cy + 34], fill=INK, width=5)
    for s in (-1, 1):
        ax = cx + s * 54
        d.line([ax, cy - 30, ax - 12, cy + 6], fill=INK, width=3)
        d.line([ax, cy - 30, ax + 12, cy + 6], fill=INK, width=3)
        d.polygon([(ax - 14, cy + 6), (ax + 14, cy + 6), (ax, cy + 26)], fill=INK)


def pic_storm(d, cx, cy):
    d.ellipse([cx - 58, cy - 18, cx + 6, cy + 14], fill=INK)
    d.ellipse([cx - 30, cy - 30, cx + 34, cy + 12], fill=INK)
    d.ellipse([cx + 8, cy - 16, cx + 58, cy + 14], fill=INK)
    for x in (cx - 52, cx - 30, cx - 8):
        d.line([x, cy + 20, x - 6, cy + 32], fill=INK, width=4)
    d.polygon(
        [(cx + 22, cy + 4), (cx + 6, cy + 30), (cx + 16, cy + 30),
         (cx + 8, cy + 40), (cx + 30, cy + 14), (cx + 19, cy + 14)],
        fill=INK,
    )


def pic_arrow(d, cx, cy):
    for i, h in enumerate((34, 24, 14)):
        x = cx - 80 + i * 20
        d.rectangle([x, cy + 30 - h, x + 14, cy + 30], fill=INK)
    d.rectangle([cx + 6, cy - 34, cx + 26, cy + 16], fill=INK)
    d.polygon([(cx - 8, cy + 14), (cx + 40, cy + 14), (cx + 16, cy + 40)], fill=INK)


def pic_gdp(d, cx, cy):
    for i, h in enumerate((16, 28, 40)):
        x = cx - 68 + i * 26
        d.rectangle([x, cy + 32 - h, x + 18, cy + 32], fill=INK)
    d.ellipse([cx + 16, cy - 28, cx + 56, cy + 12], outline=INK, width=5)
    d.line([cx + 50, cy + 6, cx + 66, cy + 22], fill=INK, width=5)


def pic_ballot(d, cx, cy):
    d.polygon(
        [(cx - 16, cy - 12), (cx + 8, cy - 38), (cx + 28, cy - 38), (cx + 4, cy - 12)],
        outline=INK, width=3,
    )
    d.rectangle([cx - 42, cy - 6, cx + 42, cy + 34], outline=INK, width=4)
    d.rectangle([cx - 20, cy - 12, cx + 20, cy - 6], fill=INK)
    d.line([cx - 26, cy + 12, cx - 10, cy + 24, cx + 26, cy + 0], fill=INK, width=6, joint="curve")


PANELS = [
    ("DRONE STRIKE KILLS TWO IN KUWAIT",
     "Two Italian workers dead; Iran denies blame.",
     pic_drone),
    ("GAZA: 10 KILLED AS HAMAS WEIGHS REPLY",
     "Israel strike kills 10; Hamas considers response.",
     pic_scale),
    ("THANKSGIVING STORMS BATTER THE US",
     "Macy's 100th parade delayed; 500,000+ homes dark.",
     pic_storm),
    ("UK MIGRATION FALLS TO 1997 LOW",
     "Net migration lowest since 1997, outside pandemic.",
     pic_arrow),
    ("TRUMP SEEKS PROBE OF 'FAKE' GDP",
     "Growth revised up to 4.3% as Trump demands inquiry.",
     pic_gdp),
    ("NZ COALITION HOLDS SLIM MAJORITY",
     "Final count: about 400,000 special votes tallied.",
     pic_ballot),
]


def draw_panel(d, x0, y0, x1, y1, headline, fact, pic):
    d.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    band_bottom = y0 + 86
    d.rectangle([x0 + 2, y0 + 2, x1 - 2, band_bottom], fill=BAND)
    d.line([x0, band_bottom, x1, band_bottom], fill=INK, width=2)
    pic(d, (x0 + x1) // 2, y0 + 44)
    inner_w = (x1 - x0) - 28
    tx = x0 + 14
    hfnt, hlines = fit_lines(d, headline, BOLD, [30, 28, 26, 24], inner_w, 2)
    y = band_bottom + 10
    for line in hlines:
        d.text((tx, y), line, font=hfnt, fill=INK)
        y += 36
    ffnt, flines = fit_lines(d, fact, REG, [21, 20, 19], inner_w, 2)
    y += 6
    for line in flines:
        d.text((tx, y), line, font=ffnt, fill=INK)
        y += 26


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 10, H - 10], outline=INK, width=5)

    title_fnt = fit_width(d, "THE WORLD IN ONE PICTURE", BOLD, 54, 976)
    centre(d, 28, "THE WORLD IN ONE PICTURE", title_fnt)
    d.line([24, 108, W - 24, 108], fill=INK, width=3)
    date_fnt = fit_width(d, "FRIDAY 27 NOVEMBER 2026", BOLD, 44, 976)
    centre(d, 120, "FRIDAY 27 NOVEMBER 2026", date_fnt)
    d.line([24, 182, W - 24, 182], fill=INK, width=4)
    d.line([24, 190, W - 24, 190], fill=INK, width=2)

    col_w, row_h = 482, 257
    for i, (headline, fact, pic) in enumerate(PANELS):
        col, row = i % 2, i // 2
        x0 = 24 + col * (col_w + 12)
        y0 = 204 + row * (row_h + 12)
        draw_panel(d, x0, y0, x0 + col_w, y0 + row_h, headline, fact, pic)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG")


if __name__ == "__main__":
    main()
