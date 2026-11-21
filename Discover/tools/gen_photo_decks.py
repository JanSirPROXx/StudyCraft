"""Generates the photo decks "Sehenswürdigkeiten der Welt" and "Seltene Tiere" (German) from Wikimedia photos.

Usage: WM_CACHE=/some/dir python3 -I gen_photo_decks.py [landmarks|animals]
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from animals_data import SECTIONS as ANIMALS
from landmarks_data import SECTIONS as LANDMARKS
from wmphotos import fetch_photos

HERE = os.path.dirname(os.path.abspath(__file__))
DECKS = os.path.join(HERE, "..", "decks")


def reset(deck_id):
    out = os.path.join(DECKS, deck_id)
    for sub in os.listdir(out) if os.path.isdir(out) else []:
        if sub not in ("deck.json", "thumbnail.jpg"):
            p = os.path.join(out, sub)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(out, exist_ok=True)
    return out


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


# Lead images that turned out to be maps, logos or otherwise unsuitable for a quiz.
EXCLUDE = {"Petronas_Towers", "Santorini", "Great_Barrier_Reef", "Olm"}


def build(deck_id, prefix, sections, make_card, question_title):
    out = reset(deck_id)
    entries, section_of = [], {}
    for section, items in sections.items():
        for item in items:
            if item[0] in EXCLUDE:
                continue
            e = dict(title=item[0], slug=item[1], row=item)
            entries.append(e)
            section_of[item[1]] = section
    kept, skipped = fetch_photos(entries, os.path.join(out, "Bilder"), prefix)
    by_section = {}
    credits = []
    for e in kept:
        by_section.setdefault(section_of[e["slug"]], []).append(make_card(e))
        credits.append(f"- {e['row'][2]}: {e['source']} ({e['lic']}{', ' + e['artist'] if e['artist'] else ''})")
    for section, cards in by_section.items():
        write(os.path.join(out, section, "Karten.md"), "@studyCraft_List\n\n" + "\n===\n".join(cards) + "\n")
    write(
        os.path.join(out, "Bildnachweise.md"),
        "Fotos von Wikimedia Commons (gemeinfrei oder Creative Commons):\n\n" + "\n".join(credits) + "\n",
    )
    print(deck_id, {s: len(c) for s, c in by_section.items()}, "skipped", len(skipped))
    for s in skipped:
        print("  skipped", s)


def landmark_card(e):
    _, slug, name, country, place, fact = e["row"]
    return (
        f"![[{e['photo']}]]\n\n**Wie heisst dieser Ort, und wo liegt er?**\n---\n**{name}**\n\n"
        f"{country}, {place}\n\n{fact}\n\n_{e['credit']}_"
    )


def animal_card(e):
    _, slug, name, latin, where, fact = e["row"]
    return (
        f"![[{e['photo']}]]\n\n**Welches Tier ist das, und wo kommt es vor?**\n---\n**{name}**\n\n"
        f"_{latin}_\n\nVorkommen: {where}\n\n{fact}\n\n_{e['credit']}_"
    )


if __name__ == "__main__":
    which = sys.argv[1:] or ["landmarks", "animals"]
    if "landmarks" in which:
        build("sehenswuerdigkeiten-der-welt", "ort", LANDMARKS, landmark_card, "")
    if "animals" in which:
        build("seltene-tiere", "tier", ANIMALS, animal_card, "")
