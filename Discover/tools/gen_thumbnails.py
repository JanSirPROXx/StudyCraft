"""Draws the 16:9 thumbnails of the Discover decks (800x450 JPEG) with Pillow.

Usage: NE_COUNTRIES=... NE_ADMIN1=... python3 -I gen_thumbnails.py   (run after the deck generators)
"""
import glob
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapkit
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from mapkit import View, load_polys, render

HERE = os.path.dirname(os.path.abspath(__file__))
DECKS = os.path.join(HERE, "..", "decks")
TW, TH = 800, 450
BOLD = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
MONO = "/System/Library/Fonts/Menlo.ttc"


def font(path, size, index=0):
    return ImageFont.truetype(path, size, index=index)


def gradient(c1, c2, diagonal=True):
    img = Image.new("RGB", (TW, TH))
    px = img.load()
    for y in range(TH):
        for x in range(TW):
            t = ((x / TW) + (y / TH)) / 2 if diagonal else y / TH
            px[x, y] = tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))
    return img


def text_shadow(d, xy, text, f, fill, shadow=(0, 0, 0, 90), offset=3):
    x, y = xy
    d.text((x + offset, y + offset), text, font=f, fill=shadow)
    d.text((x, y), text, font=f, fill=fill)


def save(img, deck_id):
    img.convert("RGB").save(os.path.join(DECKS, deck_id, "thumbnail.jpg"), "JPEG", quality=84, optimize=True)


def world(polys, fills=None, targets=(), colors=None):
    mapkit.W, mapkit.H = TW, TH
    view = View(-168, 180, -56, 84, pad=1.0, min_span=1, aspect=TW / TH)
    return render(view, polys, set(targets), ring_if_small=False, fills=fills, line=0.5)


def capitals(polys):
    mapkit.SEA, mapkit.LAND = (22, 54, 96), (52, 104, 160)
    base = world(polys).convert("RGB")
    # soften the map and darken the left side for the title
    base = base.filter(ImageFilter.GaussianBlur(0.6))
    shade = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(TW):
        sd.line([(x, 0), (x, TH)], fill=(8, 22, 46, int(200 * max(0, 1 - x / 560))))
    base = Image.alpha_composite(base.convert("RGBA"), shade)
    d = ImageDraw.Draw(base)
    # capital pins
    pins = [(2.35, 48.85), (139.7, 35.7), (149.1, -35.3), (31.2, 30.0), (77.2, 28.6), (37.6, 55.75), (116.4, 39.9), (18.4, -33.9), (106.8, -6.2)]
    view = View(-168, 180, -56, 84, pad=1.0, min_span=1, aspect=TW / TH)
    for lon, lat in pins:
        x = (lon - view.cx) * view.kx * view.scale / mapkit.SS + TW / 2
        y = (view.cy - lat) * view.scale / mapkit.SS + TH / 2
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 255, 255, 60))
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 196, 40, 255), outline=(255, 255, 255, 255), width=2)
    text_shadow(d, (44, 150), "Capitals", font(BOLD, 92), (255, 255, 255))
    text_shadow(d, (44, 255), "of the World", font(BOLD, 50), (255, 214, 102))
    save(base, "capitals-of-the-world")


def country_map(polys):
    mapkit.SEA, mapkit.LAND = (206, 226, 241), (234, 231, 224)
    mapkit.TARGET = (230, 83, 62)
    keys = {"BR", "AU", "EG", "IN", "CA"}
    img = world(polys, targets=keys).convert("RGBA")
    d = ImageDraw.Draw(img)
    # a big question mark badge
    r = 86
    cx, cy = 640, 112
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 235))
    f = font(BOLD, 130)
    w = d.textlength("?", font=f)
    d.text((cx - w / 2, cy - 80), "?", font=f, fill=(230, 83, 62))
    banner = Image.new("RGBA", (TW, 120), (255, 255, 255, 0))
    bd = ImageDraw.Draw(banner)
    for y in range(120):
        bd.line([(0, y), (TW, y)], fill=(20, 40, 70, int(215 * (y / 120) ** 1.4)))
    img.alpha_composite(banner, (0, TH - 120))
    d = ImageDraw.Draw(img)
    text_shadow(d, (36, TH - 92), "Countries on the Map", font(BOLD, 50), (255, 255, 255))
    save(img, "countries-on-the-map")


def switzerland(polys_admin1):
    img = gradient((213, 43, 30), (170, 22, 14))
    d = ImageDraw.Draw(img, "RGBA")
    # the cantons as white outlines
    mapkit.W, mapkit.H = TW, TH
    view = View(5.8, 10.6, 45.7, 47.9, pad=1.5, min_span=1, aspect=TW / TH)
    for p in polys_admin1:
        pts = view.project(mapkit.shifted(p, False))
        xy = [(x / mapkit.SS + 110, y / mapkit.SS - 5) for x, y in pts]
        if len(xy) > 2:
            d.polygon(xy, fill=(255, 255, 255, 38))
            d.line(xy + [xy[0]], fill=(255, 255, 255, 235), width=2)
    # Swiss cross
    cx, cy, a, b = 100, 90, 78, 24
    d.rounded_rectangle([cx - 56, cy - 56, cx + 56, cy + 56], radius=10, fill=(213, 43, 30, 255), outline=(255, 255, 255, 255), width=4)
    d.rectangle([cx - 8, cy - 32, cx + 8, cy + 32], fill=(255, 255, 255, 255))
    d.rectangle([cx - 32, cy - 8, cx + 32, cy + 8], fill=(255, 255, 255, 255))
    text_shadow(d, (44, 300), "Schweiz", font(BOLD, 84), (255, 255, 255), shadow=(80, 0, 0, 110))
    text_shadow(d, (46, 392), "Allgemeinwissen", font(BOLD, 34), (255, 232, 228), shadow=(80, 0, 0, 110), offset=2)
    save(img, "schweiz-allgemeinwissen")


def persons(deck="famous-persons", title="Famous Persons", colors=((53, 28, 96), (18, 12, 44)), cover=None):
    files = sorted(glob.glob(os.path.join(DECKS, deck, "Bilder", "*.jpg")))
    random.Random(7).shuffle(files)
    if cover:  # hand-picked file names
        files = [os.path.join(DECKS, deck, "Bilder", name) for name in cover]
    img = gradient(*colors)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(40):  # confetti dots
        x, y, r = random.randint(0, TW), random.randint(0, TH), random.randint(2, 5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, random.randint(30, 80)))
    slots = [(150, 160, 112), (330, 110, 92), (500, 175, 120), (676, 120, 96), (260, 310, 96), (430, 345, 86), (620, 320, 104), (60, 330, 70), (740, 255, 60)]
    colors = [(255, 196, 40), (255, 90, 120), (80, 200, 255), (120, 230, 150)]
    for i, (cx, cy, r) in enumerate(slots):
        if i >= len(files):
            break
        p = Image.open(files[i]).convert("RGB")
        side = min(p.size)
        top = 0  # faces are usually in the upper part
        p = p.crop(((p.width - side) // 2, top, (p.width + side) // 2, top + side)).resize((2 * r, 2 * r), Image.LANCZOS)
        mask = Image.new("L", (2 * r, 2 * r), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
        d.ellipse([cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6], fill=colors[i % 4] + (255,))
        img.paste(p, (cx - r, cy - r), mask)
    banner = Image.new("RGBA", (TW, 150), (0, 0, 0, 0))
    bd = ImageDraw.Draw(banner)
    for y in range(150):
        bd.line([(0, y), (TW, y)], fill=(12, 8, 30, int(235 * (y / 150) ** 1.3)))
    img = img.convert("RGBA")
    img.alpha_composite(banner, (0, TH - 150))
    d = ImageDraw.Draw(img)
    text_shadow(d, (36, TH - 96), title, font(BOLD, 62), (255, 255, 255))
    save(img, deck)


def computer_science():
    img = gradient((10, 14, 28), (28, 20, 60), diagonal=True)
    d = ImageDraw.Draw(img, "RGBA")
    code = [
        [("def ", (255, 123, 114)), ("binary_search", (210, 168, 255)), ("(a, x):", (230, 237, 243))],
        [("    lo, hi = ", (230, 237, 243)), ("0", (121, 192, 255)), (", ", (230, 237, 243)), ("len", (210, 168, 255)), ("(a) - ", (230, 237, 243)), ("1", (121, 192, 255))],
        [("    ", (230, 237, 243)), ("while ", (255, 123, 114)), ("lo <= hi:", (230, 237, 243))],
        [("        mid = (lo + hi) // ", (230, 237, 243)), ("2", (121, 192, 255))],
        [("        ", (230, 237, 243)), ("if ", (255, 123, 114)), ("a[mid] == x:", (230, 237, 243))],
        [("            ", (230, 237, 243)), ("return ", (255, 123, 114)), ("mid", (230, 237, 243))],
        [("    ", (230, 237, 243)), ("return ", (255, 123, 114)), ("-1", (121, 192, 255)), ("  # O(log n)", (139, 148, 158))],
    ]
    f = font(MONO, 19)
    x0, y0 = 450, 80
    d.rounded_rectangle([x0 - 24, y0 - 24, x0 + 336, y0 + 7 * 34 + 14], radius=18, fill=(13, 17, 23, 215), outline=(255, 255, 255, 40), width=2)
    for i, c in enumerate((255, 95, 86), 0):
        pass
    for dot, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([x0 - 8 + dot * 22, y0 - 14, x0 + 6 + dot * 22, y0], fill=col)
    for row, segments in enumerate(code):
        x = x0 - 8
        for text, col in segments:
            d.text((x, y0 + 14 + row * 34), text, font=f, fill=col)
            x += d.textlength(text, font=f)
    text_shadow(d, (36, 70), "100", font(BOLD, 150), (255, 214, 102))
    text_shadow(d, (40, 238), "Computer Science", font(BOLD, 38), (255, 255, 255))
    text_shadow(d, (40, 288), "Questions", font(BOLD, 38), (255, 255, 255))
    # difficulty bars
    for i, (label, col) in enumerate([("Easy", (48, 209, 88)), ("Medium", (255, 159, 10)), ("Hard", (255, 69, 58))]):
        x = 40 + i * 118
        d.rounded_rectangle([x, 372, x + 106, 408], radius=18, fill=col + (255,))
        f2 = font(BOLD, 20)
        w = d.textlength(label, font=f2)
        d.text((x + 53 - w / 2, 379), label, font=f2, fill=(255, 255, 255))
    save(img, "computer-science-100")


def fit(path, w, h):
    im = Image.open(path).convert("RGB")
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 3
    return im.crop((x, y, x + w, y + h))


def rounded(im, radius):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=radius, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def banner(img, height, color, strength=235):
    img = img.convert("RGBA")
    b = Image.new("RGBA", (TW, height), (0, 0, 0, 0))
    bd = ImageDraw.Draw(b)
    for y in range(height):
        bd.line([(0, y), (TW, y)], fill=color + (int(strength * (y / height) ** 1.3),))
    img.alpha_composite(b, (0, TH - height))
    return img


def flags_deck():
    files = sorted(glob.glob(os.path.join(DECKS, "flaggen-der-welt", "Bilder", "*.png")))
    pick = [f for f in files if os.path.basename(f)[7:9] in ("ch", "jp", "br", "za", "in", "ca", "au", "fr", "eg", "ke", "no", "ar", "kr", "tr", "pe", "nz", "mx", "it")]
    img = gradient((14, 36, 74), (8, 16, 38)).convert("RGBA")
    cw, chh, gap = 120, 80, 12
    cols = 6
    x0, y0 = (TW - (cols * cw + (cols - 1) * gap)) // 2, 20
    for i, f in enumerate(pick[:18]):
        fl = Image.open(f).convert("RGB")
        fl = fl.resize((cw, int(cw * fl.height / fl.width)), Image.LANCZOS)
        fl = fl.crop((0, max(0, (fl.height - chh) // 2), cw, max(0, (fl.height - chh) // 2) + min(chh, fl.height)))
        tile = rounded(fl, 8)
        x, y = x0 + (i % cols) * (cw + gap), y0 + (i // cols) * (chh + gap)
        img.alpha_composite(tile, (x, y))
    img = banner(img, 190, (6, 12, 30))
    d = ImageDraw.Draw(img)
    text_shadow(d, (36, TH - 112), "Flaggen der Welt", font(BOLD, 62), (255, 255, 255))
    text_shadow(d, (38, TH - 44), "194 Länder erkennen", font(BOLD, 28), (255, 214, 102), offset=2)
    save(img, "flaggen-der-welt")


def photo_collage(deck_id, folder, title, subtitle, colors, circles=False):
    files = sorted(glob.glob(os.path.join(DECKS, folder, "Bilder", "*.jpg")))
    random.Random(11).shuffle(files)
    img = gradient(*colors).convert("RGBA")
    if circles:
        d = ImageDraw.Draw(img, "RGBA")
        slots = [(130, 150, 104), (300, 95, 84), (470, 170, 108), (650, 110, 90), (250, 300, 90), (420, 330, 80), (610, 310, 96), (60, 320, 62), (745, 240, 56)]
        ring = [(255, 214, 102), (255, 255, 255), (120, 230, 150), (80, 200, 255)]
        for i, (cx, cy, r) in enumerate(slots):
            if i >= len(files):
                break
            p = fit(files[i], 2 * r, 2 * r)
            mask = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(mask).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
            d.ellipse([cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6], fill=ring[i % 4] + (255,))
            img.paste(p, (cx - r, cy - r), mask)
    else:
        layout = [(24, 24, 380, 250), (420, 24, 356, 150), (420, 190, 168, 84), (608, 190, 168, 84), (24, 266, 250, 110), (290, 290, 486, 90)]
        for i, (x, y, w, h) in enumerate(layout):
            if i >= len(files):
                break
            img.alpha_composite(rounded(fit(files[i], w, h), 18), (x, y))
    img = banner(img, 170, colors[1])
    d = ImageDraw.Draw(img)
    text_shadow(d, (36, TH - 106), title, font(BOLD, 56), (255, 255, 255))
    text_shadow(d, (38, TH - 40), subtitle, font(BOLD, 26), (255, 226, 140), offset=2)
    save(img, deck_id)


def swiss_map_deck():
    base = Image.open(os.path.join(DECKS, "schweiz-auf-der-karte", "Bilder", "see-05.png")).convert("RGB").resize((TW, TH * 4 // 3))
    img = base.crop((0, 60, TW, 60 + TH)).convert("RGBA")
    img = banner(img, 230, (170, 22, 14), 240)
    d = ImageDraw.Draw(img)
    r = 52
    cx, cy = 620, 150
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 235))
    d.polygon([(cx, cy + 46), (cx - 22, cy + 8), (cx + 22, cy + 8)], fill=(213, 43, 30, 255))
    d.ellipse([cx - 22, cy - 34, cx + 22, cy + 10], fill=(213, 43, 30, 255))
    d.ellipse([cx - 9, cy - 21, cx + 9, cy - 3], fill=(255, 255, 255, 255))
    text_shadow(d, (36, TH - 130), "Schweiz auf der Karte", font(BOLD, 54), (255, 255, 255), shadow=(80, 0, 0, 120))
    text_shadow(d, (38, TH - 60), "Seen, Berge, Pässe, Orte", font(BOLD, 30), (255, 232, 228), shadow=(80, 0, 0, 120), offset=2)
    save(img, "schweiz-auf-der-karte")


def history_deck():
    img = gradient((92, 64, 38), (38, 24, 14))
    d = ImageDraw.Draw(img, "RGBA")
    serif = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
    if not os.path.exists(serif):
        serif = BOLD
    years = [("476", 34, 30, 70), ("1066", 330, 60, 84), ("1492", 560, 30, 78), ("1789", 60, 150, 92), ("1876", 360, 170, 74), ("1969", 560, 140, 96)]
    for text, x, y, size in years:
        d.text((x + 3, y + 3), text, font=font(serif, size), fill=(0, 0, 0, 90))
        d.text((x, y), text, font=font(serif, size), fill=(236, 210, 150, 235))
    img = banner(img, 190, (24, 14, 8))
    d = ImageDraw.Draw(img)
    text_shadow(d, (36, TH - 112), "Geschichte & Erfindungen", font(BOLD, 52), (255, 255, 255))
    text_shadow(d, (38, TH - 44), "Wer, wann, wo?", font(BOLD, 28), (240, 200, 120), offset=2)
    save(img, "geschichte-und-erfindungen")


def aha_deck():
    img = gradient((255, 176, 46), (226, 62, 87))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(11)
    for _ in range(26):  # rays and sparks around the exclamation mark
        x, y, r = rnd.randint(0, TW), rnd.randint(0, TH), rnd.randint(6, 26)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(20, 55)))
    cx, cy = 600, 190
    for i in range(16):
        a = i * math.pi / 8
        d.line([(cx + 120 * math.cos(a), cy + 120 * math.sin(a)), (cx + 190 * math.cos(a), cy + 190 * math.sin(a))], fill=(255, 255, 255, 120), width=7)
    d.ellipse([cx - 100, cy - 100, cx + 100, cy + 100], fill=(255, 255, 255, 235))
    f = font(BOLD, 190)
    d.text((cx - 28, cy - 128), "!", font=f, fill=(226, 62, 87))
    img = banner(img, 190, (90, 12, 40))
    d = ImageDraw.Draw(img)
    text_shadow(d, (36, TH - 112), "Aha!", font(BOLD, 74), (255, 255, 255))
    text_shadow(d, (38, TH - 44), "Mythen, Rätsel, Reihenfolgen", font(BOLD, 28), (255, 224, 150), offset=2)
    save(img, "aha")


def economics_deck():
    img = gradient((6, 40, 36), (4, 14, 20))
    d = ImageDraw.Draw(img, "RGBA")
    for gx in range(0, TW, 80):
        d.line([(gx, 0), (gx, TH)], fill=(255, 255, 255, 14), width=1)
    for gy in range(0, TH, 60):
        d.line([(0, gy), (TW, gy)], fill=(255, 255, 255, 14), width=1)
    rnd = random.Random(5)
    pts, y = [], 250
    for i in range(0, 13):
        y += rnd.randint(-48, 40) - 8
        pts.append((i * 66, max(40, min(300, y))))
    d.line(pts, fill=(48, 209, 120, 255), width=5, joint="curve")
    d.polygon(pts + [(pts[-1][0], TH), (0, TH)], fill=(48, 209, 120, 40))
    for p in pts[::3]:
        d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=(255, 255, 255, 255), outline=(48, 209, 120, 255), width=3)
    text_shadow(d, (440, 30), "2026", font(BOLD, 130), (255, 214, 102))
    img = banner(img, 180, (4, 14, 20))
    d = ImageDraw.Draw(img)
    text_shadow(d, (36, TH - 108), "Economics 2026", font(BOLD, 62), (255, 255, 255))
    text_shadow(d, (38, TH - 42), "Zinsen, Inflation, Gold, Öl, Zölle", font(BOLD, 26), (140, 235, 180), offset=2)
    save(img, "economics-2026")


PUBQUIZ_PALETTES = [  # one per edition from 3 on, so the editions are easy to tell apart in the list
    ((20, 80, 160), (60, 200, 190)), ((150, 30, 80), (250, 150, 60)), ((20, 110, 80), (150, 210, 80)),
    ((70, 50, 150), (220, 80, 160)), ((160, 60, 20), (240, 190, 60)), ((30, 60, 110), (110, 150, 230)),
    ((110, 30, 120), (240, 110, 140)), ((10, 90, 110), (70, 190, 120)),
]


def pubquiz(n):
    top, bottom = ((88, 40, 150), (232, 98, 60)) if n < 3 else PUBQUIZ_PALETTES[(n - 3) % len(PUBQUIZ_PALETTES)]
    img = gradient(top, bottom)
    d = ImageDraw.Draw(img, "RGBA")
    for cx, cy, r, a in [(660, 120, 210, 40), (730, 360, 150, 30), (120, 400, 160, 25)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, a))
    f = font(BOLD, 330)
    w = d.textlength("?", font=f)
    d.text((630 - w / 2 + 6, 20 + 6), "?", font=f, fill=(0, 0, 0, 70))
    d.text((630 - w / 2, 20), "?", font=f, fill=(255, 226, 140, 255))
    text_shadow(d, (40, 70), "PUBQUIZ", font(BOLD, 96), (255, 255, 255))
    d.rounded_rectangle([40, 200, 330, 270], radius=35, fill=(255, 255, 255, 255))
    f2 = font(BOLD, 40)
    t = f"Edition {n}"
    d.text((185 - d.textlength(t, font=f2) / 2, 212), t, font=f2, fill=top + (255,))
    text_shadow(d, (40, 330), "Knifflig, aber fair.", font(BOLD, 36), (255, 255, 255), offset=2)
    text_shadow(d, (40, 380), "Jede Woche neu", font(BOLD, 30), (255, 226, 140), offset=2)
    save(img, f"pubquiz-edition-{n:02d}")


if __name__ == "__main__":
    only = set(sys.argv[1:])
    polys = None
    if not only or only & {"capitals", "map"}:
        polys = load_polys(
            os.environ["NE_COUNTRIES"], lambda p: p["ISO_A2_EH"] if p["ISO_A2_EH"] != "-99" else p["ADM0_A3"]
        )
    if not only or "capitals" in only:
        capitals(polys)
    if not only or "map" in only:
        country_map(polys)
    if not only or "ch" in only:
        cantons = [c for c in load_polys(os.environ["NE_ADMIN1"], lambda p: "CH" if p["iso_a2"] == "CH" else None) if c.key]
        switzerland(cantons)
    if not only or "persons" in only:
        persons()
    if not only or "persons2" in only:
        persons("famous-persons-02", "Famous Persons 2", ((16, 66, 104), (8, 20, 48)))
    if not only or "cs" in only:
        computer_science()
    if not only or "flags" in only:
        flags_deck()
    if not only or "landmarks" in only:
        photo_collage("sehenswuerdigkeiten-der-welt", "sehenswuerdigkeiten-der-welt", "Sehenswürdigkeiten", "der Welt: Foto sehen, Ort nennen", ((12, 62, 96), (8, 24, 48)))
    if not only or "animals" in only:
        photo_collage("seltene-tiere", "seltene-tiere", "Seltene Tiere", "Nicht die üblichen Verdächtigen", ((20, 92, 64), (8, 36, 28)), circles=True)
    if not only or "swissmap" in only:
        swiss_map_deck()
    if not only or "history" in only:
        history_deck()
    if not only or "economics" in only:
        economics_deck()
    if not only or "aha" in only:
        aha_deck()
    if not only or "pubquiz" in only:
        import glob
        nums = sorted(int(a) for a in only if a.isdigit())
        if not nums:  # without a number: every edition that exists
            nums = sorted(int(os.path.basename(f)[8:10]) for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pubquiz_[0-9][0-9].py")))
        for n in nums:
            pubquiz(n)
