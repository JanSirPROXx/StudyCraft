"""Generates the German text decks: Pubquiz editions, "Geschichte und Erfindungen", "Economics 2026".

Usage: python3 -I gen_text_decks.py [pubquiz|history|economics]
Pubquiz: pass the edition module via PUBQUIZ=pubquiz_01 (default pubquiz_01), id becomes pubquiz-edition-01.
"""
import importlib
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
DECKS = os.path.join(HERE, "..", "decks")


def build(deck_id, categories, file_name="Fragen.md"):
    out = os.path.join(DECKS, deck_id)
    os.makedirs(out, exist_ok=True)
    for sub in os.listdir(out):
        if sub not in ("deck.json", "thumbnail.jpg", "Bilder", "Bildnachweise.md"):
            p = os.path.join(out, sub)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    total = 0
    for category, qa in categories.items():
        # an optional third item is a picture shown above the question
        cards = [(f"![[{img[0]}]]\n\n" if img else "") + f"**{q}**\n---\n{a}" for q, a, *img in qa]
        total += len(cards)
        os.makedirs(os.path.join(out, category), exist_ok=True)
        with open(os.path.join(out, category, file_name), "w", encoding="utf-8") as f:
            f.write("@studyCraft_List\n\n" + "\n===\n".join(cards) + "\n")
    print(deck_id, total)


if __name__ == "__main__":
    which = sys.argv[1:] or ["pubquiz", "history", "economics"]
    if "pubquiz" in which:
        mod = importlib.import_module(os.environ.get("PUBQUIZ", "pubquiz_01"))
        build(f"pubquiz-edition-{mod.EDITION:02d}", mod.CATEGORIES)
    if "history" in which:
        import history_data

        build("geschichte-und-erfindungen", history_data.CATEGORIES)
    if "economics" in which:
        import economics_data

        build("economics-2026", economics_data.CATEGORIES)
