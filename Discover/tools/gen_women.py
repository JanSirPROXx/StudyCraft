"""Erzeugt das Deck „Historische Frauen“ (Daten in women_data.py) mit freien Porträts von Wikimedia Commons.

Aufruf: WM_CACHE=/ein/ordner python3 -I gen_women.py, danach build_catalog.py
"""
import datetime
import json
import os
import re
import shutil
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen_thumbnails import persons
from women_data import PERSONS
from wmphotos import fetch_photos

DECK_ID = "historische-frauen"
OUT = os.path.join(HERE, "..", "decks", DECK_ID)
KEEP = {"deck.json", "thumbnail.jpg"}

# Wo das Titelbild bei Wikipedia fehlt, nicht frei ist oder nicht die Person zeigt: Datei auf Commons.
FILES = {
    "Indira Gandhi": "Indira Gandhi 1966 crop.jpg",
    "Margaret Thatcher": "Margaret Thatcher (1983) (cropped).jpg",
    "Hypatia": "Hypatia portrait.png",
    "Dorothy Hodgkin": "Professor Dorothy Hodgkin.jpg",
    "Vera Rubin": "Unidentified astronomer and Vera Rubin, 1988.jpg",
    "Angelica Kauffman": "Angelika Kauffmann Selbstbildnis mit Büste der Minerva 1780.jpg",
    "Sappho": "Bust Sappho Musei Capitolini MC1164 (cropped).jpg",
    "Wu Zetian": "A Tang Dynasty Empress Wu Zetian.JPG",
    "Eleanor of Aquitaine": "Replica effigy of Eleanor of Aquitaine, V&A London 03.jpg",
    "Valentina Tereshkova": "RIAN archive 612748 Valentina Tereshkova.jpg",
    "Elly Beinhorn": "Elly Beinhorn 1931.jpg",
}
# Ausschnitt (links, oben, rechts, unten) als Anteil, wo noch jemand anderes auf dem Bild ist.
CROPS = {"Vera Rubin": (0.46, 0.08, 1.0, 1.0)}
# Gut erkennbare Gesichter für das Vorschaubild.
COVER = ["frida-kahlo", "marie-curie", "kaiserin-elisabeth-sisi", "nofretete", "amelia-earhart", "josephine-baker",
         "elisabeth-i", "rosa-parks", "ada-lovelace"]

META = dict(
    title="Historische Frauen",
    subtitle="Gesichter erkennen: Herrscherinnen, Forscherinnen, Rebellinnen",
    language="de",
    tags=["Frauen", "Geschichte", "Porträts", "Wissenschaft", "Kunst", "Bilder"],
    folderName="Historische Frauen",
    thumbnail="thumbnail.jpg",
    categories=["menschen", "geschichte"],
    featured=True,
)


def slug(name):
    text = unicodedata.normalize("NFKD", name.replace("ß", "ss")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def main():
    os.makedirs(OUT, exist_ok=True)
    for sub in os.listdir(OUT):
        if sub not in KEEP:
            p = os.path.join(OUT, sub)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    entries = [dict(title=t, slug=slug(n), name=n, years=y, cat=c, text=b, file=FILES.get(t), crop=CROPS.get(t)) for t, n, y, c, b in PERSONS]
    assert len({e["slug"] for e in entries}) == len(entries), "doppelter Name"
    kept, skipped = fetch_photos(entries, os.path.join(OUT, "Bilder"), "frau", max_side=640, log=lambda *_: None)
    by_cat = {}
    for e in kept:
        by_cat.setdefault(e["cat"], []).append(
            f"![[{e['photo']}]]\n\n**Wer ist das?**\n---\n**{e['name']}** ({e['years']})\n\n{e['text']}\n\n_{e['credit']}_"
        )
    for cat, cards in by_cat.items():
        os.makedirs(os.path.join(OUT, cat), exist_ok=True)
        with open(os.path.join(OUT, cat, "Porträts.md"), "w", encoding="utf-8") as f:
            f.write("@studyCraft_List\n\n" + "\n===\n".join(cards) + "\n")
    with open(os.path.join(OUT, "Bildnachweise.md"), "w", encoding="utf-8") as f:
        f.write("Bilder von Wikimedia Commons (gemeinfrei oder Creative Commons), verkleinert, zum Teil zugeschnitten:\n\n")
        f.writelines(f"- {e['name']}: {e['source']} ({e['lic']}{', ' + e['artist'] if e['artist'] else ''})\n" for e in kept)

    path = os.path.join(OUT, "deck.json")
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    meta = dict(
        META,
        description=f"Wer ist das? {len(kept)} Frauen, die Geschichte geschrieben haben, von Hatschepsut und Kleopatra über "
        "Marie Curie und Sophie Scholl bis Wangari Maathai. Jede Karte zeigt ein Porträt, die Rückseite nennt Name, "
        "Lebensdaten und eine Besonderheit. Die Bilder stammen von Wikimedia Commons.",
        revision=old.get("revision", 0) + 1,
        added=old.get("added", datetime.date.today().isoformat()),
        order=old.get("order", 5),
    )
    if "leaderboard" in old:
        meta["leaderboard"] = old["leaderboard"]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
        f.write("\n")
    persons(DECK_ID, "Historische Frauen", ((122, 28, 84), (40, 12, 48)), [f"frau-{c}.jpg" for c in COVER])
    print({c: len(v) for c, v in by_cat.items()}, "gesamt", len(kept))
    for s in skipped:
        print("  übersprungen", s)


if __name__ == "__main__":
    main()
