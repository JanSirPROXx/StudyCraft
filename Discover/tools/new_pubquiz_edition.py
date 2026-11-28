"""Starts a new weekly Pubquiz edition.

Usage: python3 -I new_pubquiz_edition.py 2
Creates tools/pubquiz_02.py from the template of edition 1 (empty categories to fill in), the deck folder with
deck.json, and prints the next steps. Edit pubquiz_02.py, then:
  PUBQUIZ=pubquiz_02 python3 -I gen_text_decks.py pubquiz
  python3 -I gen_thumbnails.py pubquiz 2
  python3 -I build_catalog.py
"""
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
n = int(sys.argv[1])
module = os.path.join(HERE, f"pubquiz_{n:02d}.py")
if os.path.exists(module):
    sys.exit(f"{module} exists already")
template = open(os.path.join(HERE, "pubquiz_01.py"), encoding="utf-8").read()
head = template.split("CATEGORIES = {")[0].replace("EDITION = 1", f"EDITION = {n}").replace("Edition 1", f"Edition {n}")
cats = ["Geografie und Reisen", "Geschichte", "Wissenschaft und Technik", "Natur und Tiere", "Essen und Trinken",
        "Kultur, Film und Musik", "Sport", "Sprache und Wörter", "Schätzfragen"]
body = "CATEGORIES = {\n" + "".join(f'    "{c}": [\n        # ("Frage?", "**Antwort**"),\n    ],\n' for c in cats) + "}\n"
open(module, "w", encoding="utf-8").write(head + body)
deck = os.path.join(HERE, "..", "decks", f"pubquiz-edition-{n:02d}")
os.makedirs(deck, exist_ok=True)
meta = dict(
    order=11 + n, title=f"Pubquiz – Edition {n}", subtitle="Knifflige Fragen aus allen Gebieten, jede Woche neu",
    description="Neun Kategorien mit je rund zehn Fragen: Geografie, Geschichte, Wissenschaft, Natur, Essen, Kultur, Sport, Sprache und Schätzfragen. Nicht die ganz leichten, sondern die, bei denen am Tisch diskutiert wird.",
    language="de", tags=["Pubquiz", "Allgemeinwissen", "Quiz"], folderName=f"Pubquiz - Edition {n}", revision=1,
    thumbnail="thumbnail.jpg", categories=["quiz"], series="pubquiz", seriesOrder=n,
    added=datetime.date.today().isoformat(),
)
json.dump(meta, open(os.path.join(deck, "deck.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("Created", module, "and", deck)
