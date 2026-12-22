"""Generates the German topic decks from tools/topics/<name>.py (META, THEME, CATEGORIES).

Usage: python3 -I gen_topic_decks.py geschichte_europas [more names]
Writes decks/<id>/<Kategorie>/Fragen.md, deck.json (keeps an existing leaderboard) and thumbnail.jpg.
Then run: python3 -I build_catalog.py
"""
import datetime
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "topics"))
import gen_text_decks
from gen_thumbnails import BOLD, TH, TW, banner, font, gradient, save, text_shadow
from PIL import Image, ImageDraw, ImageOps

DECKS = os.path.join(HERE, "..", "decks")


def thumbnail(deck_id, meta, theme):
    img = gradient(theme["top"], theme["bottom"])
    if theme.get("photo"):  # picture of the deck as cover instead of a glyph
        photo = Image.open(os.path.join(DECKS, deck_id, "Bilder", theme["photo"])).convert("RGB")
        img = ImageOps.fit(photo, img.size, Image.LANCZOS).convert(img.mode)
    d = ImageDraw.Draw(img, "RGBA")
    for cx, cy, r, a in [] if theme.get("photo") else [(660, 110, 200, 38), (740, 340, 140, 28), (110, 400, 150, 22)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, a))
    big = theme.get("glyph", "")
    f = font(theme.get("glyph_font", BOLD), theme.get("glyph_size", 230))
    w = d.textlength(big, font=f)
    d.text((610 - w / 2 + 6, 30 + 6), big, font=f, fill=(0, 0, 0, 70))
    d.text((610 - w / 2, 30), big, font=f, fill=theme["accent"] + (235,))
    img = banner(img, 200, theme["banner"])
    d = ImageDraw.Draw(img)
    text_shadow(d, (36, TH - 122), meta["title"], font(BOLD, theme.get("title_size", 54)), (255, 255, 255))
    text_shadow(d, (38, TH - 50), theme["tagline"], font(BOLD, 28), theme["accent"], offset=2)
    save(img, deck_id)


def run(name):
    mod = importlib.import_module(name)
    deck_id = mod.DECK_ID
    folder = os.path.join(DECKS, deck_id)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "deck.json")
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    meta = dict(mod.META)
    meta.setdefault("language", "de")
    meta["folderName"] = meta["title"]
    meta["thumbnail"] = "thumbnail.jpg"
    meta["revision"] = old.get("revision", 0) + 1 if old else 1
    meta["added"] = old.get("added", datetime.date.today().isoformat())
    meta["order"] = old.get("order", mod.ORDER)
    if "leaderboard" in old:
        meta["leaderboard"] = old["leaderboard"]
    json.dump(meta, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    categories = mod.CATEGORIES
    if hasattr(mod, "illustrate"):
        categories = mod.illustrate(categories, os.path.join(folder, "Bilder"))
    gen_text_decks.build(deck_id, categories)
    thumbnail(deck_id, meta, mod.THEME)


if __name__ == "__main__":
    for n in sys.argv[1:]:
        run(n)
