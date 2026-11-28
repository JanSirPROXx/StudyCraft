"""Lists the Game Center leaderboards the quiz ranking needs, one per deck, and can write them into deck.json.

The app reports a quiz score to Apple's Game Center and asks for the rank; there is no server of our own. Apple
requires every leaderboard to exist in App Store Connect first, so this is a two-step job:

  1. python3 -I leaderboards.py              prints the ids and names to create (App Store Connect >
                                             your app > Services > Game Center > Leaderboards)
  2. python3 -I leaderboards.py --apply      after they exist: writes "leaderboard" into each deck.json
     python3 -I build_catalog.py             and rebuilds the catalog; push to publish

Pass deck ids to limit it, e.g. `leaderboards.py --apply pubquiz-edition-01 flaggen-der-welt`.

Suggested settings in App Store Connect for every leaderboard:
  Score format      Integer
  Sort order        High to low
  Score submission  Best score
  Type              Classic, or Recurring (weekly) if the ranking should reset every week
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DECKS = os.path.join(HERE, "..", "decks")


def leaderboard_id(deck_id):
    return "quiz." + deck_id.replace("-", "_")


def main(argv):
    apply = "--apply" in argv
    only = [a for a in argv if not a.startswith("--")]
    rows = []
    for deck_id in sorted(os.listdir(DECKS)):
        path = os.path.join(DECKS, deck_id, "deck.json")
        if not os.path.isfile(path) or (only and deck_id not in only):
            continue
        meta = json.load(open(path, encoding="utf-8"))
        rows.append((deck_id, path, meta))
    if not rows:
        sys.exit("no decks found")

    if not apply:
        width = max(len(leaderboard_id(d)) for d, _, _ in rows)
        print(f"{'Leaderboard ID'.ljust(width)}  Name")
        for deck_id, _, meta in rows:
            print(f"{leaderboard_id(deck_id).ljust(width)}  {meta['title']}")
        print(f"\n{len(rows)} leaderboards. Create them in App Store Connect, then run with --apply.")
        return

    for deck_id, path, meta in rows:
        indent = 2 if open(path, encoding="utf-8").read().startswith('{\n  "') else 1
        meta["leaderboard"] = leaderboard_id(deck_id)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=indent)
            f.write("\n")
        print("set", deck_id, "->", meta["leaderboard"])
    print("\nNow run build_catalog.py and push.")


main(sys.argv[1:])
