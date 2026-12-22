"""Duplicate check for topic decks.  python3 -I check_topics.py geschichte_europas [more]
Compares every question of the named topic modules with all questions in all other decks (decks/*/**/Fragen.md,
excluding the decks being checked) and with each other. Flags: similar wording (word overlap) or the same bold key
answer with some shared words."""
import glob, importlib, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "topics")]
STOP = set("der die das den dem des ein eine einen einem einer eines und oder von vom zu zum zur im in am an auf mit für wie was wer wo wann wie welche welcher welches welchen welchem ist sind war wurde wurden hat haben hiess heisst man sich nicht auch als bei aus nach über um durch es sie er ihr ihre sein seine wird viele ungefähr".split())
def words(t): return {w for w in re.findall(r"[a-zäöüß0-9]+", t.lower().replace("**", "")) if w not in STOP and len(w) > 2}
def key(a):
    m = re.match(r"\*\*(.+?)\*\*", a); return " ".join(sorted(words(m.group(1)))) if m else ""
names = sys.argv[1:]
mods = {n: importlib.import_module(n) for n in names}
own = {m.DECK_ID for m in mods.values()}
pool = []
for f in glob.glob(os.path.join(HERE, "..", "decks", "*", "*", "Fragen.md")) + glob.glob(os.path.join(HERE, "..", "decks", "*", "Fragen.md")):
    deck = f.split("decks/")[1].split("/")[0]
    if deck in own: continue
    for card in open(f, encoding="utf-8").read().split("\n===\n"):
        if "\n---\n" not in card: continue
        q, a = card.replace("@studyCraft_List", "").strip().split("\n---\n", 1)
        pool.append((deck, q.strip("* \n"), a))
seen = []
flag = 0
for n, m in mods.items():
    for cat, qs in m.CATEGORIES.items():
        for q, a in qs:
            wq, k = words(q), key(a)
            wa = words(a)
            cands = [(d, q2, a2) for d, q2, a2 in pool] + [(n2, q2, a2) for n2, q2, a2 in seen]
            for d, q2, a2 in cands:
                w2 = words(q2)
                j = len(wq & w2) / max(1, len(wq | w2))
                ka = key(a2)
                same = bool(k) and k == ka
                if j >= 0.5 or (same and j >= 0.15) or (len(wq & w2) >= 3 and j >= 0.25):
                    flag += 1; print(f"[{n}] {q!r}\n    ~ [{d}] {q2!r}")
                    break
            seen.append((n, q, a))
print("flagged", flag, "of", len(seen))
