#!/usr/bin/env python3
"""Photo-collage card builder.  See README.md.

  python3 build_card.py                         build with card.local.json or card.json
  python3 build_card.py --config presets/wedding.json
  python3 build_card.py --out-dir /some/folder  write outputs somewhere else
  python3 build_card.py --shuffle               new color-balanced photo order
  python3 build_card.py --swap 21 4             swap two numbered photos
  python3 build_card.py --move 19 22            move photo 19 to just after photo 22
Numbers are the ones printed on the numbered preview (left-to-right, top-to-bottom).
"""

import argparse
import glob
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))


def P(*parts):
    """Path inside the project folder."""
    return os.path.join(HERE, *parts)


DEFAULTS = {
    "headline": ["Celebrating", "Together"],  # big script lines (1-3 lines)
    "headline_image": "",  # optional white-on-transparent PNG used instead of headline
    "message": "Add a short message here",
    "names": "Name & Name · Date",
    "footer": "Add another message here (RSVP, example.com, etc.)",  # "" for none
    "background": "#000000",
    "margin": 0.25,  # inches of background kept clear around the content (see README)
    "text_color": "#ffffff",
    "photo_dir": "images",
    "layout": "layout.json",
    "output_dir": "output",
    "output_prefix": "Card",
    "layout_mode": "auto",  # "auto" | "grid" | "flow" (see README)
    "text_width": 680,
    "text_height": 640,  # size in px of the text block in flow mode
    "cols": 8,
    "rows": 4,
    "text_block": {"rows": [1, 2], "cols": [2, 3, 4]},
    "names_size": 68,
    "fonts": {
        "script": "assets/fonts/GreatVibes-Regular.ttf",
        "serif": "assets/fonts/CrimsonText-Regular.ttf",
        "serif_italic": "assets/fonts/CrimsonText-Italic.ttf",
        "bold": "assets/fonts/CrimsonText-Bold.ttf",
    },
}
# print geometry, 300 dpi: 7x5 in card, 6x4 in canvas
H, W57, W46 = 1500, 2100, 2250
BORDER = 75  # set from cfg["margin"] by set_margin()
GAP = 4  # space between photos


def load_config(path):
    cfg = json.loads(json.dumps(DEFAULTS))
    if not path:
        path = (
            P("card.local.json")
            if os.path.exists(P("card.local.json"))
            else P("card.json")
        )
    if os.path.exists(path):
        with open(path) as fh:
            user = json.load(fh)
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    set_margin(cfg["margin"])
    return cfg


def set_margin(inches):
    """Set the content inset from the card edge, in inches.

    The default 0.25 is 0.125 for trimming plus 0.125 printer-safe area.
    """
    global BORDER
    inches = float(inches)
    if not 0 <= inches <= 1:
        raise SystemExit(f"margin must be between 0 and 1 inch (got {inches})")
    BORDER = round(inches * 300)


def rel(p):
    return p if os.path.isabs(p) else P(p)


def font(cfg, key, size):
    return ImageFont.truetype(rel(cfg["fonts"][key]), size)


def load(path):
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def cover(im, w, h, fy=0.4):
    s = max(w / im.width, h / im.height)
    r = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (r.width - w) // 2
    y = round((r.height - h) * fy)
    return r.crop((x, y, x + w, y + h))


def text_cells(cfg):
    tb = cfg["text_block"]
    return {(r, c) for r in tb["rows"] for c in tb["cols"]}


def slots(cfg):
    tc = text_cells(cfg)
    return [
        (r, c)
        for r in range(cfg["rows"])
        for c in range(cfg["cols"])
        if (r, c) not in tc
    ]


def photo_files(cfg):
    d = rel(cfg["photo_dir"])
    names = sorted(
        {
            os.path.basename(p)
            for e in ("*.jpg", "*.jpeg", "*.JPG", "*.JPEG", "*.png")
            for p in glob.glob(os.path.join(d, e))
        }
    )
    real = [n for n in names if not n.startswith("placeholder_")]
    return (
        real if real else names
    )  # placeholders are used only when there are no real photos


_aspect = {}


def aspect(cfg, f):
    """width / height of the photo after EXIF rotation (cached)."""
    if f not in _aspect:
        im = ImageOps.exif_transpose(Image.open(os.path.join(rel(cfg["photo_dir"]), f)))
        _aspect[f] = im.width / im.height
    return _aspect[f]


def is_landscape(cfg, f):
    return aspect(cfg, f) > 1


# ---------------- geometry: where does every photo go? ----------------
# Each function returns (rects, text_rect):
#   rects[i] = (x, y, w, h, row) for order[i]
#   text_rect = (x0, x1, y0, y1)
def grid_geometry(cfg, order):
    cols, rows = cfg["cols"], cfg["rows"]
    cells = slots(cfg)
    if sum(2 if is_landscape(cfg, f) else 1 for f in order) != len(cells):
        raise ValueError("count")
    tw = (W57 - 2 * BORDER - (cols - 1) * GAP) / cols
    th = (H - 2 * BORDER - (rows - 1) * GAP) / rows

    def X(c):
        return round(BORDER + c * (tw + GAP))

    def Y(r):
        return round(BORDER + r * (th + GAP))

    cw, ch = X(1) - X(0) - GAP, Y(1) - Y(0) - GAP
    rects = []
    i = 0
    for f in order:
        r, c = cells[i]
        if is_landscape(cfg, f):
            if i + 1 >= len(cells) or cells[i + 1] != (r, c + 1):
                raise ValueError("landscape")
            rects.append((X(c), Y(r), X(c + 1) + cw - X(c), ch, r))
            i += 2
        else:
            rects.append((X(c), Y(r), cw, ch, r))
            i += 1
    tb = cfg["text_block"]
    return rects, (
        X(min(tb["cols"])),
        X(max(tb["cols"])) + cw,
        Y(min(tb["rows"])),
        Y(max(tb["rows"])) + ch,
    )


def split_counts(n, weights):
    """Split n photos over segments by weight; every segment gets at least 1."""
    k = len(weights)
    tot = sum(weights)
    ideal = [n * w / tot for w in weights]
    cnt = [max(1, int(x)) for x in ideal]
    while sum(cnt) < n:
        cnt[max(range(k), key=lambda i: ideal[i] - cnt[i])] += 1
    while sum(cnt) > n:
        cnt[
            max((i for i in range(k) if cnt[i] > 1), key=lambda i: cnt[i] - ideal[i])
        ] -= 1
    return cnt


def flow_plan(cfg, n):
    """Pick the number of rows so tiles come out roughly 3:4.

    Also decides which rows hold the text block.
    """
    availW, availH = W57 - 2 * BORDER, H - 2 * BORDER
    tw_ = cfg["text_width"]
    best = None
    for R in range(2, 9):
        h = (availH - (R - 1) * GAP) / R
        tr = (
            2
            if R == 2
            else min(R - 2, max(1, round((cfg["text_height"] + GAP) / (h + GAP))))
        )
        start = (R - tr) // 2
        side = (availW - tw_ - 2 * GAP) / 2
        segs = []
        for r in range(R):
            segs += [(r, side), (r, side)] if start <= r < start + tr else [(r, availW)]
        if len(segs) > n:
            continue
        est = sum(w / (0.75 * h + GAP) for _, w in segs)
        score = abs(est - n) / n
        if best is None or score < best[0]:
            best = (score, R, h, start, tr, segs)
    if best is None:
        sys.exit(f"Need at least 4 photos for this layout (found {n}).")
    return best[1:]


def flow_geometry(cfg, order):
    availW = W57 - 2 * BORDER
    _, h, start, tr, segs = flow_plan(cfg, len(order))
    tw_ = cfg["text_width"]
    counts = split_counts(len(order), [w for _, w in segs])
    rects = []
    i = 0
    for (r, sw), k in zip(segs, counts):
        # a row split by the text block has a left segment first, then a right one
        first_in_row = not rects or rects[-1][4] != r
        if sw == availW or first_in_row:
            x0 = BORDER
        else:
            x0 = BORDER + sw + GAP + tw_ + GAP
        y = round(BORDER + r * (h + GAP))
        asp = [min(1.6, max(0.6, aspect(cfg, f))) for f in order[i : i + k]]
        inner = sw - (k - 1) * GAP
        widths = [round(inner * a / sum(asp)) for a in asp]
        widths[-1] += round(inner) - sum(widths)
        x = round(x0)
        for wdt in widths:
            rects.append((x, y, wdt, round(h), r))
            x += wdt + GAP
        i += k
    ty0 = round(BORDER + start * (h + GAP))
    ty1 = round(BORDER + (start + tr) * (h + GAP) - GAP)
    cx = W57 // 2
    return rects, (cx - tw_ // 2, cx + tw_ // 2, ty0, ty1)


def pick_mode(cfg, order):
    m = cfg["layout_mode"]
    if m in ("grid", "flow"):
        return m
    try:
        grid_geometry(cfg, order)
        return "grid"
    except ValueError:
        return "flow"


def geometry(cfg, order, mode=None):
    mode = mode or pick_mode(cfg, order)
    return (grid_geometry if mode == "grid" else flow_geometry)(cfg, order)


def neighbors(rects):
    out = []
    for i, a in enumerate(rects):
        for j in range(i + 1, len(rects)):
            b = rects[j]
            if abs(a[4] - b[4]) > 1:
                continue
            if a[4] == b[4]:
                touch = (
                    abs(a[0] + a[2] - b[0]) <= GAP + 1
                    or abs(b[0] + b[2] - a[0]) <= GAP + 1
                )
            else:
                touch = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]) > 0
            if touch:
                out.append((i, j))
    return out


def shuffle_layout(cfg, files):
    """Color-balanced photo order.

    Neighbors differ in color, and each region is close to the overall average.
    """
    feat = {
        f: cover(load(os.path.join(rel(cfg["photo_dir"]), f)), 250, 350)
        .resize((1, 1), Image.BOX)
        .getpixel((0, 0))
        for f in files
    }
    gm = [sum(feat[f][i] for f in files) / len(files) for i in range(3)]
    mode = cfg["layout_mode"]
    if mode == "auto":
        mode = (
            "grid"
            if sum(2 if is_landscape(cfg, f) else 1 for f in files) == len(slots(cfg))
            else "flow"
        )

    def cost(seq):
        try:
            rects, _ = geometry(cfg, seq, mode)
        except ValueError:
            return 1e9
        c = 0
        for i, j in neighbors(rects):
            c -= min(math.dist(feat[seq[i]], feat[seq[j]]), 120)
        reg = {}
        for f, (x, y, w, h, _) in zip(seq, rects):
            reg.setdefault(
                (int((y + h / 2) * 2 // H), int((x + w / 2) * 4 // W57)), []
            ).append(f)
        for v in reg.values():
            for i in range(3):
                c += len(v) * abs(sum(feat[f][i] for f in v) / len(v) - gm[i]) * 1.5
        return c

    iters = max(2500, min(20000, 400000 // max(1, len(files)) // 4))
    best = None
    for seed in range(4):
        random.seed(seed)
        seq = list(files)
        cur = 1e9
        for _ in range(500):
            random.shuffle(seq)
            cur = cost(seq)
            if cur < 1e8:
                break
        T = 40
        for _ in range(iters):
            i, j = random.sample(range(len(seq)), 2)
            seq[i], seq[j] = seq[j], seq[i]
            n = cost(seq)
            if n < cur or random.random() < math.exp(min(0, cur - n) / T):
                cur = n
            else:
                seq[i], seq[j] = seq[j], seq[i]
            T = max(0.5, T * (0.02 ** (1 / iters)))
        if best is None or cur < best[0]:
            best = (cur, list(seq))
    return best[1]


def fit_font(cfg, key, text, size, max_w, d):
    while size > 8:
        f = font(cfg, key, size)
        b = d.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= max_w:
            break
        size -= 1
    return f, b


def draw_text_block(img, cfg, tx0, tx1, ty0, ty1):
    d = ImageDraw.Draw(img)
    cx = (tx0 + tx1) // 2
    bw = tx1 - tx0
    bh = ty1 - ty0
    col = cfg["text_color"]
    # fixed-size pieces: (kind, text, font, bbox, gap_after)
    msg = cfg["message"]
    names = cfg["names"]
    foot = cfg["footer"]
    parts = []
    if msg:
        f, b = fit_font(cfg, "serif", msg, 58, bw - 60, d)
        parts.append(("text", msg, f, b, 18))
    if names:
        f, b = fit_font(cfg, "serif", names, cfg["names_size"], bw - 40, d)
        parts.append(("text", names, f, b, 26 if foot else 0))
    if foot:
        f, b = fit_font(cfg, "serif_italic", foot, 30, bw - 60, d)
        parts.append(("text", foot, f, b, 0))
    # headline
    below = sum((p[3][3] - p[3][1]) + p[4] for p in parts)
    head_gap = 24 if parts else 0
    max_h = bh - below - head_gap - 60
    if cfg["headline_image"]:
        lay = Image.open(rel(cfg["headline_image"])).convert("RGBA")
        s = min(1.0, bw / lay.width, max_h / lay.height)
        lay = lay.resize((round(lay.width * s), round(lay.height * s)), Image.LANCZOS)
        mask = lay.split()[3]
    elif cfg["headline"]:
        lines = cfg["headline"]
        size = 320
        while True:
            f = font(cfg, "script", size)
            bbs = [d.textbbox((0, 0), t, font=f) for t in lines]
            gap = -int(size * 0.10)
            hh = sum(b[3] - b[1] for b in bbs) + gap * (len(lines) - 1)
            ww = max(b[2] - b[0] for b in bbs)
            if (ww <= bw - 40 and hh <= max_h) or size <= 40:
                break
            size -= 4
        mask = Image.new("L", (ww, hh), 0)
        md = ImageDraw.Draw(mask)
        y = 0
        for t, b in zip(lines, bbs):
            md.text(((ww - (b[2] - b[0])) // 2 - b[0], y - b[1]), t, font=f, fill=255)
            y += b[3] - b[1] + gap
    else:
        mask = None
    total = (mask.height + head_gap if mask else 0) + sum(
        (p[3][3] - p[3][1]) + p[4] for p in parts
    )
    y = (ty0 + ty1) // 2 - total // 2
    if mask:
        img.paste(col, (cx - mask.width // 2, y), mask)
        y += mask.height + head_gap
    for _, t, f, b, gap in parts:
        w = b[2] - b[0]
        d.text((cx - w // 2 - b[0], y - b[1]), t, font=f, fill=col)
        y += (b[3] - b[1]) + gap


def render(cfg, order, numbered=False):
    img = Image.new("RGB", (W57, H), cfg["background"])
    pd = rel(cfg["photo_dir"])
    rects, (tx0, tx1, ty0, ty1) = geometry(cfg, order)
    for f, (x, y, w, h, _) in zip(order, rects):
        img.paste(cover(load(os.path.join(pd, f)), w, h, 0.5 if w > h else 0.4), (x, y))
    draw_text_block(img, cfg, tx0, tx1, ty0, ty1)
    if numbered:
        d = ImageDraw.Draw(img)
        nf = font(cfg, "bold", 72)
        for n, (x, y, *_) in enumerate(rects, 1):
            cx, cy = x + 60, y + 60
            d.ellipse(
                (cx - 48, cy - 48, cx + 48, cy + 48),
                fill="black",
                outline="white",
                width=4,
            )
            d.text((cx, cy), str(n), font=nf, fill="white", anchor="mm")
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config")
    ap.add_argument("--out-dir")
    ap.add_argument("--shuffle", action="store_true")
    ap.add_argument(
        "--margin",
        type=float,
        help="override the margin in inches (default from config, 0.25)",
    )
    ap.add_argument("--swap", nargs=2, type=int)
    ap.add_argument("--move", nargs=2, type=int, metavar=("N", "AFTER"))
    a = ap.parse_args()
    cfg = load_config(rel(a.config) if a.config else None)
    if a.margin is not None:
        cfg["margin"] = a.margin
        set_margin(a.margin)
    files = photo_files(cfg)
    lp = rel(cfg["layout"])
    if not files:
        sys.exit(f"No photos found in {rel(cfg['photo_dir'])}")
    if a.shuffle or not os.path.exists(lp):
        order = shuffle_layout(cfg, files)
    else:
        with open(lp) as fh:
            order = json.load(fh)["order"]
        new = [f for f in files if f not in order]
        gone = [f for f in order if f not in files]
        if new or gone:
            sys.exit(
                f"{os.path.basename(lp)} is out of date. "
                f"New photos: {new}  Missing photos: {gone}. "
                "Run with --shuffle or edit it."
            )
    if a.swap:
        i, j = (n - 1 for n in a.swap)
        order[i], order[j] = order[j], order[i]
    if a.move:
        n, after = a.move
        item = order[n - 1]
        anchor = order[after - 1]
        order.remove(item)
        order.insert(order.index(anchor) + 1, item)
    try:
        geometry(cfg, order)
    except ValueError:
        need = sum(2 if is_landscape(cfg, f) else 1 for f in order)
        sys.exit(
            f"layout_mode is 'grid': the grid has {len(slots(cfg))} photo cells "
            f"but your {len(order)} photos need {need} (portrait = 1 cell, "
            "landscape = 2, and a landscape needs a free cell to its right). "
            "Use layout_mode 'auto' or 'flow', or change cols/rows/text_block."
        )
    with open(lp, "w") as fh:
        json.dump({"order": order}, fh, indent=1)
    out = a.out_dir or rel(cfg["output_dir"])
    os.makedirs(out, exist_ok=True)
    pre = cfg["output_prefix"]
    card = render(cfg, order)
    card.save(os.path.join(out, f"{pre}.png"))
    wide = Image.new("RGB", (W46, H), cfg["background"])
    wide.paste(card, ((W46 - W57) // 2, 0))
    wide.save(os.path.join(out, f"{pre} 4x6.png"))
    render(cfg, order, True).save(os.path.join(out, f"{pre} numbered.png"))
    with open(os.path.join(out, f"{pre} numbers.json"), "w") as fh:
        json.dump({str(n): f for n, f in enumerate(order, 1)}, fh, indent=1)
    print("wrote", os.path.join(out, pre) + " (5x7), 4x6, numbered")


if __name__ == "__main__":
    main()
