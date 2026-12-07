#!/usr/bin/env python3
"""Generate generic placeholder 'photos' into images/.

Makes 20 of them (14 portrait + 6 landscape). They are only used when images/ has no
real photos. Run: python3 make_placeholders.py
"""

import colorsys
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "images")
os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(HERE, "assets", "fonts", "CrimsonText-Bold.ttf")
random.seed(7)


def shade(h, s, v):
    return tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h % 1, s, v))


def make(i, w, h):
    hue = (i * 0.137) % 1.0  # spread hues evenly
    top, bot = shade(hue, 0.35, 0.98), shade(hue + 0.06, 0.55, 0.80)
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):  # vertical gradient sky
        t = y / h
        d.line(
            [(0, y), (w, y)],
            fill=tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3)),
        )
    ground = shade(hue + 0.1, 0.5, 0.55)  # soft hills
    d.ellipse((-w * 0.3, h * 0.62, w * 0.7, h * 1.3), fill=ground)
    d.ellipse((w * 0.3, h * 0.70, w * 1.4, h * 1.4), fill=shade(hue + 0.12, 0.5, 0.45))
    fig = shade(
        hue + 0.5, 0.25, 0.35
    )  # two simple figures (a generic 'couple' silhouette)
    for cx, s in ((w * 0.38, 1.0), (w * 0.64, 0.92)):
        r = w * 0.09 * s
        cy = h * 0.60
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fig)
        d.ellipse((cx - r * 2.0, cy + r * 1.15, cx + r * 2.0, cy + r * 6.0), fill=fig)
    f = ImageFont.truetype(FONT, int(w * 0.075))
    label = f"PHOTO {i:02d}"
    b = d.textbbox((0, 0), label, font=f)
    d.text(
        ((w - (b[2] - b[0])) / 2 - b[0], h * 0.30), label, font=f, fill=(255, 255, 255)
    )
    return im


for i in range(1, 21):
    landscape = i > 14
    make(i, 1200 if landscape else 900, 900 if landscape else 1200).save(
        os.path.join(OUT, f"placeholder_{i:02d}.jpg"), quality=82
    )


def ignored(name, sub, w=900, h=1200):
    im = Image.new("RGB", (w, h), (70, 70, 74))
    d = ImageDraw.Draw(im)
    for y in range(0, h, 60):
        d.line(
            [(0, y), (w, y + 60)], fill=(84, 84, 88), width=6
        )  # hatching = "not used"
    f1 = ImageFont.truetype(FONT, int(w * 0.13))
    f2 = ImageFont.truetype(FONT, int(w * 0.062))
    for text, f, y in (
        ("IGNORED", f1, h * 0.40),
        (f"images/{sub}/", f2, h * 0.52),
        ("not used on the card", f2, h * 0.58),
    ):
        b = d.textbbox((0, 0), text, font=f)
        d.text(((w - (b[2] - b[0])) / 2 - b[0], y), text, font=f, fill=(235, 235, 235))
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    im.save(os.path.join(OUT, sub, name), quality=82)


for n in (1, 2, 3):
    ignored(f"placeholder_ignored_{n:02d}.jpg", "ignore")
for n in (1, 2):
    ignored(f"placeholder_ignored_{n:02d}.jpg", "ignore2")
print(
    "wrote 20 placeholders (14 portrait + 6 landscape) to images/ "
    "plus examples in images/ignore and images/ignore2"
)
