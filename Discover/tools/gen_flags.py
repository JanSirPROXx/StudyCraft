"""Generates the deck "Flaggen der Welt" (German): flag image -> country, capital, continent.

Flag images: flagcdn.com (free to use). Usage: python3 -I gen_flags.py
"""
import os
import shutil
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from countries_data import flag
from countries_de import CONTINENTS, NOTES, load

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "decks", "flaggen-der-welt")
CACHE = os.environ.get("FLAG_CACHE", "/tmp/studycraft-flags")


def download(iso):
    path = os.path.join(CACHE, iso.lower() + ".png")
    if not os.path.exists(path):
        req = urllib.request.Request(f"https://flagcdn.com/w640/{iso.lower()}.png", headers={"User-Agent": "StudyCraftDeckBuilder/1.0"})
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    open(path, "wb").write(r.read())
                break
            except Exception:
                time.sleep(2 + attempt * 3)
        else:
            raise RuntimeError(iso)
        time.sleep(0.15)
    return path


def main():
    os.makedirs(CACHE, exist_ok=True)
    for sub in os.listdir(OUT) if os.path.isdir(OUT) else []:
        if sub not in ("deck.json", "thumbnail.jpg"):
            p = os.path.join(OUT, sub)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    rows = load()
    os.makedirs(os.path.join(OUT, "Bilder"), exist_ok=True)
    for continent in CONTINENTS:
        cards = []
        for r in sorted((r for r in rows if r["continent"] == continent), key=lambda r: r["name"]):
            src = download(r["iso"])
            name = f"flagge-{r['iso'].lower()}.png"
            shutil.copy(src, os.path.join(OUT, "Bilder", name))
            back = f"{flag(r['iso'])} **{r['name']}**\n\nHauptstadt: {r['capital']}"
            if r["iso"] in NOTES:
                back += f"\n\n{NOTES[r['iso']]}"
            cards.append(f"![[{name}]]\n\n**Welches Land hat diese Flagge?**\n---\n{back}")
        os.makedirs(os.path.join(OUT, continent), exist_ok=True)
        open(os.path.join(OUT, continent, "Flaggen.md"), "w", encoding="utf-8").write(
            "@studyCraft_List\n\n" + "\n===\n".join(cards) + "\n"
        )
        print(continent, len(cards), flush=True)
    open(os.path.join(OUT, "Bildnachweise.md"), "w", encoding="utf-8").write(
        "Flaggenbilder: flagcdn.com (frei nutzbar).\n"
    )


if __name__ == "__main__":
    main()
