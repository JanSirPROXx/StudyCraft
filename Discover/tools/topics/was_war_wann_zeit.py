"""Pictures for the deck "Was war wann?": a timeline with a red mark under every answer and, where one exists,
a photo or reconstruction above the question (was_war_wann_fotos.json, files waswann-foto-*.jpg in Bilder/).

Times are years before today; negative values lie in the future. The scale follows from the oldest value.
"""
import hashlib
import json
import os

from gen_thumbnails import BOLD, font
from PIL import Image, ImageDraw

MRD, MIO = 1_000_000_000, 1_000_000

# (part of the question, label, [(from, to), ...])
ENTRIES = [
    ("Urknall?", "vor 13,8 Mrd. Jahren", [(13.8 * MRD, 13.8 * MRD)]),
    ("entstand die Erde", "vor 4,54 Mrd. Jahren", [(4.54 * MRD, 4.54 * MRD)]),
    ("entstand der Mond", "vor 4,5 Mrd. Jahren", [(4.5 * MRD, 4.5 * MRD)]),
    ("ältesten Mineralkörner", "vor 4,4 Mrd. Jahren", [(4.4 * MRD, 4.4 * MRD)]),
    ("Sonnensystem", "vor 4,6 Mrd. Jahren", [(4.6 * MRD, 4.6 * MRD)]),
    ("Roten Riesen", "in 5 Mrd. Jahren", [(-5 * MRD, -5 * MRD)]),
    ("Andromeda", "lange geschätzt: in 4–5 Mrd. Jahren", [(-4 * MRD, -5 * MRD)]),
    ("ersten Galaxien", "100–280 Mio. Jahre nach dem Urknall", [(13.7 * MRD, 13.52 * MRD)]),
    ("Spuren von Leben", "vor mindestens 3,5 Mrd. Jahren", [(3.8 * MRD, 3.5 * MRD)]),
    ("Photosynthese", "vor 3–2,7 Mrd. Jahren", [(3 * MRD, 2.7 * MRD)]),
    ("Sauerstoff in der Atmosphäre", "vor 2,4 Mrd. Jahren", [(2.4 * MRD, 2.4 * MRD)]),
    ("Zellen mit Zellkern", "vor 2 Mrd. Jahren", [(2 * MRD, 2 * MRD)]),
    ("Schneeballerde", "vor 720–635 Mio. Jahren", [(720 * MIO, 635 * MIO)]),
    ("Vielzeller", "vor 600–575 Mio. Jahren", [(600 * MIO, 575 * MIO)]),
    ("Kambrische Explosion", "vor 539 Mio. Jahren", [(539 * MIO, 539 * MIO)]),
    ("Pilzfossilien", "vor 1 Mrd. Jahren", [(1 * MRD, 1 * MRD)]),
    ("Pflanzen an Land", "vor 470 Mio. Jahren", [(470 * MIO, 470 * MIO)]),
    ("von Pilzen besetzt", "vor 420–370 Mio. Jahren", [(420 * MIO, 370 * MIO)]),
    ("ersten Wälder", "vor 385 Mio. Jahren", [(385 * MIO, 385 * MIO)]),
    ("Karbonwälder", "vor 359–299 Mio. Jahren", [(359 * MIO, 299 * MIO)]),
    ("Sauerstoff hatte die Luft", "Karbon: vor 359–299 Mio. Jahren", [(359 * MIO, 299 * MIO)]),
    ("Holz abzubauen", "vor rund 300 Mio. Jahren", [(300 * MIO, 300 * MIO)]),
    ("Blütenpflanzen?", "vor 140–130 Mio. Jahren", [(140 * MIO, 130 * MIO)]),
    ("Gräser", "vor mindestens 66 Mio. Jahren", [(66 * MIO, 66 * MIO)]),
    ("Ginkgos", "seit 270 Mio. Jahren", [(270 * MIO, 0)]),
    ("einzelne Baum", "vor 4800 Jahren gekeimt", [(4800, 4800)]),
    ("ersten Wirbeltiere", "vor 520 Mio. Jahren", [(520 * MIO, 520 * MIO)]),
    ("ersten Haie", "vor 450 Mio. Jahren", [(450 * MIO, 450 * MIO)]),
    ("Tiktaalik", "vor 375 Mio. Jahren", [(375 * MIO, 375 * MIO)]),
    ("Tiere an Land?", "vor 430 bis 370 Mio. Jahren", [(430 * MIO, 370 * MIO)]),
    ("ersten Insekten", "vor 400–330 Mio. Jahren", [(400 * MIO, 330 * MIO)]),
    ("Megalodon", "vor 23–3,6 Mio. Jahren", [(23 * MIO, 3.6 * MIO)]),
    ("Trilobiten aus", "vor 252 Mio. Jahren", [(252 * MIO, 252 * MIO)]),
    ("Frösche", "vor 250 Mio. Jahren", [(250 * MIO, 250 * MIO)]),
    ("Spinnentiere", "seit 430–380 Mio. Jahren", [(430 * MIO, 380 * MIO)]),
    ("Kakerlaken", "seit 300 Mio. Jahren", [(300 * MIO, 0)]),
    ("Bienen", "seit 120 Mio. Jahren", [(120 * MIO, 0)]),
    ("Quallen", "seit über 500 Mio. Jahren", [(580 * MIO, 0)]),
    ("ersten Dinosaurier", "vor 245–230 Mio. Jahren", [(245 * MIO, 230 * MIO)]),
    ("Nicht-Vogel-Dinosaurier", "vor 66 Mio. Jahren", [(66 * MIO, 66 * MIO)]),
    ("Archaeopteryx", "vor 150 Mio. Jahren", [(150 * MIO, 150 * MIO)]),
    ("Brachiosaurus", "vor 154–150 Mio. Jahren", [(154 * MIO, 150 * MIO)]),
    ("Titanosaurier", "vor 100–66 Mio. Jahren", [(100 * MIO, 66 * MIO)]),
    ("Flugsaurier", "vor 230–66 Mio. Jahren", [(230 * MIO, 66 * MIO)]),
    ("Ichthyosaurier", "vor 250–90 Mio. Jahren", [(250 * MIO, 90 * MIO)]),
    ("herrschten die Dinosaurier", "von 230 bis 66 Mio. Jahren", [(230 * MIO, 66 * MIO)]),
    ("Schildkröten", "vor 220 Mio. Jahren", [(220 * MIO, 220 * MIO)]),
    ("Triceratops", "vor 68–66 Mio. Jahren", [(68 * MIO, 66 * MIO)]),
    ("Velociraptor", "vor 75–71 Mio. Jahren", [(75 * MIO, 71 * MIO)]),
    ("Spinosaurus", "vor 99–93 Mio. Jahren", [(99 * MIO, 93 * MIO)]),
    ("Gebirge ist der Jura", "Jura: vor 201–145 Mio. Jahren", [(201 * MIO, 145 * MIO)]),
    ("Krokodil-Verwandten", "vor 230–200 Mio. Jahren", [(230 * MIO, 200 * MIO)]),
    ("grösste Massenaussterben", "vor 252 Mio. Jahren", [(252 * MIO, 252 * MIO)]),
    ("Massenaussterben gab es", "die fünf grossen Massenaussterben",
     [(a * MIO, a * MIO) for a in (445, 372, 252, 201, 66)]),
    ("Temperaturmaximum", "vor 56 Mio. Jahren", [(56 * MIO, 56 * MIO)]),
    ("Antarktis dauerhaft", "vor 34 Mio. Jahren", [(34 * MIO, 34 * MIO)]),
    ("Mittelmeer", "vor 5,9–5,3 Mio. Jahren", [(5.9 * MIO, 5.3 * MIO)]),
    ("Landbrücke", "vor rund 3 Mio. Jahren", [(3 * MIO, 3 * MIO)]),
    ("Eiszeitalter", "seit 2,6 Mio. Jahren", [(2.6 * MIO, 0)]),
    ("Maximum der letzten Eiszeit", "vor 26 000–20 000 Jahren", [(26000, 20000)]),
    ("Sahara-Raum", "vor 14 500–5500 Jahren", [(14500, 5500)]),
    ("Toba", "vor 74 000 Jahren", [(74000, 74000)]),
    ("Pangäa", "vor 335–200 Mio. Jahren", [(335 * MIO, 200 * MIO)]),
    ("Himalaya", "seit 50 Mio. Jahren", [(50 * MIO, 0)]),
    ("Alpen", "vor 35–15 Mio. Jahren", [(35 * MIO, 15 * MIO)]),
    ("Holozän", "seit 11 700 Jahren", [(11700, 0)]),
    ("Doggerland", "vor 8000 Jahren", [(8000, 8000)]),
    ("Tyrannosaurus aus", "vor 66 Mio. Jahren", [(66 * MIO, 66 * MIO)]),
    ("ersten Säugetiere", "vor 225–205 Mio. Jahren", [(225 * MIO, 205 * MIO)]),
    ("noch an Land gingen", "vor 50 Mio. Jahren", [(50 * MIO, 50 * MIO)]),
    ("Fledermäuse", "vor 52 Mio. Jahren", [(52 * MIO, 52 * MIO)]),
    ("ersten Primaten", "vor 65–55 Mio. Jahren", [(65 * MIO, 55 * MIO)]),
    ("lebten Mammuts", "vor 5 Mio. bis 4000 Jahren", [(5 * MIO, 4000)]),
    ("Smilodon", "vor 10 000 Jahren", [(10000, 10000)]),
    ("Höhlenbär", "vor 24 000 Jahren", [(24000, 24000)]),
    ("Wollhaarnashorn", "vor 14 000 Jahren", [(14000, 14000)]),
    ("Hund zum Haustier", "vor 40 000–15 000 Jahren", [(40000, 15000)]),
    ("Dodo", "um 1681", [(345, 345)]),
    ("Schimpanse und Mensch", "vor 7–6 Mio. Jahren", [(7 * MIO, 6 * MIO)]),
    ("Lucy", "vor 3,2 Mio. Jahren", [(3.2 * MIO, 3.2 * MIO)]),
    ("Homo erectus", "vor 1,9 Mio. Jahren", [(1.9 * MIO, 1.9 * MIO)]),
    ("Feuer kontrolliert", "vor 1 Mio. bis 400 000 Jahren", [(1 * MIO, 400000)]),
    ("Homo sapiens auf", "vor 300 000 Jahren", [(300000, 300000)]),
    ("Afrika dauerhaft", "vor 70 000–60 000 Jahren", [(70000, 60000)]),
    ("Neandertaler aus", "vor 40 000 Jahren", [(40000, 40000)]),
    ("Menschen nach Amerika", "vor mindestens 23 000 Jahren", [(23000, 23000)]),
    ("Lascaux", "vor 17 000 Jahren", [(17000, 17000)]),
    ("Göbekli", "vor 11 600 Jahren", [(11600, 11600)]),
    ("Landwirtschaft", "vor 11 000–10 000 Jahren", [(11000, 10000)]),
    ("Schrift erfunden", "vor 5200 Jahren", [(5200, 5200)]),
    ("Steinwerkzeuge", "vor 3,3 Mio. Jahren", [(3.3 * MIO, 3.3 * MIO)]),
    ("Laetoli", "vor 3,66 Mio. Jahren", [(3.66 * MIO, 3.66 * MIO)]),
    ("nach Australien", "vor 65 000–50 000 Jahren", [(65000, 50000)]),
    ("Flöten", "vor 40 000 Jahren", [(40000, 40000)]),
    ("erste Brot", "vor 14 400 Jahren", [(14400, 14400)]),
    ("Ötzi", "vor 5300 Jahren", [(5300, 5300)]),
    ("hölzerne Rad", "vor 5150 Jahren", [(5150, 5150)]),
    ("Pferd domestiziert", "vor 5500 Jahren", [(5500, 5500)]),
    ("Neuseeland", "um 1250–1300 n. Chr.", [(776, 726)]),
    ("mit Perlen", "vor mindestens 75 000 Jahren", [(75000, 75000)]),
    ("LUCA", "vor 4,2 Mrd. Jahren", [(4.2 * MRD, 4.2 * MRD)]),
]

GREY, GREEN, BLUE, SAND, VIOLET = (206, 208, 214), (178, 214, 170), (170, 202, 232), (236, 214, 160), (206, 188, 226)


def band(start, end, name, color):
    return start, end, name, color


# name of the scale: left end, right end, caption, bands, ticks
SCALES = {
    "future": (0, -10 * MRD, "Zeitstrahl: die nächsten 10 Milliarden Jahre", [band(0, -10 * MRD, "Zukunft", GREY)],
               [(0, "heute"), (-2.5 * MRD, "2,5"), (-5 * MRD, "5"), (-7.5 * MRD, "7,5"), (-10 * MRD, "10 Mrd.")]),
    "universe": (13.8 * MRD, 0, "Zeitstrahl: seit dem Urknall",
                 [band(13.8 * MRD, 4.6 * MRD, "noch keine Erde", GREY), band(4.6 * MRD, 0, "Erde", BLUE)],
                 [(13.8 * MRD, "13,8 Mrd."), (10 * MRD, "10"), (5 * MRD, "5"), (0, "heute")]),
    "earth": (4.6 * MRD, 0, "Zeitstrahl: die ganze Erdgeschichte",
              [band(4.6 * MRD, 4 * MRD, "Hadaikum", SAND), band(4 * MRD, 2.5 * MRD, "Archaikum", VIOLET),
               band(2.5 * MRD, 539 * MIO, "Proterozoikum", BLUE), band(539 * MIO, 0, "Tiere", GREEN)],
              [(4.6 * MRD, "4,6 Mrd."), (3 * MRD, "3"), (2 * MRD, "2"), (1 * MRD, "1"), (0, "heute")]),
    "animals": (750 * MIO, 0, "Zeitstrahl: die letzten 750 Millionen Jahre",
                [band(750 * MIO, 539 * MIO, "vor dem Kambrium", GREY), band(539 * MIO, 485 * MIO, "Kam", GREEN),
                 band(485 * MIO, 444 * MIO, "Ord", BLUE), band(444 * MIO, 419 * MIO, "Sil", VIOLET),
                 band(419 * MIO, 359 * MIO, "Devon", SAND), band(359 * MIO, 299 * MIO, "Karbon", GREY),
                 band(299 * MIO, 252 * MIO, "Perm", GREEN), band(252 * MIO, 201 * MIO, "Trias", VIOLET),
                 band(201 * MIO, 145 * MIO, "Jura", BLUE), band(145 * MIO, 66 * MIO, "Kreide", GREEN),
                 band(66 * MIO, 0, "Säuger", SAND)],
                [(750 * MIO, "750 Mio."), (500 * MIO, "500"), (250 * MIO, "250"), (0, "heute")]),
    "mammals": (66 * MIO, 0, "Zeitstrahl: seit dem Ende der Dinosaurier",
                [band(66 * MIO, 56 * MIO, "Paläozän", GREEN), band(56 * MIO, 34 * MIO, "Eozän", SAND),
                 band(34 * MIO, 23 * MIO, "Oligozän", VIOLET), band(23 * MIO, 5.3 * MIO, "Miozän", BLUE),
                 band(5.3 * MIO, 0, "", GREY)],
                [(66 * MIO, "66 Mio."), (50 * MIO, "50"), (25 * MIO, "25"), (0, "heute")]),
    "hominins": (8 * MIO, 0, "Zeitstrahl: die letzten 8 Millionen Jahre",
                 [band(8 * MIO, 5.3 * MIO, "Miozän", BLUE), band(5.3 * MIO, 2.6 * MIO, "Pliozän", GREEN),
                  band(2.6 * MIO, 0, "Eiszeitalter", GREY)],
                 [(8 * MIO, "8 Mio."), (6 * MIO, "6"), (4 * MIO, "4"), (2 * MIO, "2"), (0, "heute")]),
    "sapiens": (400000, 0, "Zeitstrahl: die letzten 400 000 Jahre",
                [band(400000, 130000, "frühere Eiszeiten", BLUE), band(130000, 115000, "", SAND),
                 band(115000, 11700, "letzte Eiszeit", GREY), band(11700, 0, "", SAND)],
                [(400000, "400 000"), (300000, "300 000"), (200000, "200 000"), (100000, "100 000"), (0, "heute")]),
    "iceage": (30000, 0, "Zeitstrahl: die letzten 30 000 Jahre",
               [band(30000, 11700, "Eiszeit", BLUE), band(11700, 0, "Warmzeit (Holozän)", SAND)],
               [(30000, "30 000"), (20000, "20 000"), (10000, "10 000"), (0, "heute")]),
    "history": (2026, 0, "Zeitstrahl: seit Christi Geburt",
                [band(2026, 1526, "Antike", SAND), band(1526, 526, "Mittelalter", VIOLET), band(526, 0, "Neuzeit", GREEN)],
                [(2026, "Chr. Geburt"), (1026, "1000"), (526, "1500"), (0, "heute")]),
}


def scale_for(spans):
    oldest = max(a for a, _ in spans)
    if oldest < 0:
        return "future"
    if oldest > 4.6 * MRD:
        return "universe"
    if oldest > 750 * MIO:
        return "earth"
    if oldest >= 66 * MIO:
        return "animals"
    if oldest > 8 * MIO:
        return "mammals"
    if oldest > 400000:
        return "hominins"
    if oldest > 30000:
        return "sapiens"
    if oldest > 2000:
        return "iceage"
    return "history"


W, H, X0, X1, TOP, BOTTOM = 1200, 390, 50, 1150, 195, 280
INK, MUTED, RED, PAPER = (28, 30, 36), (105, 108, 118), (214, 36, 40), (247, 247, 250)


def draw(label, spans, path):
    left, right, caption, bands, ticks = SCALES[scale_for(spans)]
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    def x(t):
        return X0 + (X1 - X0) * min(1, max(0, (left - t) / (left - right)))

    size = 62
    while d.textlength(label, font=font(BOLD, size)) > X1 - X0:
        size -= 2
    d.text((X0, 24), label, font=font(BOLD, size), fill=RED)
    d.text((X0, 105), caption, font=font(BOLD, 32), fill=MUTED)

    for start, end, _, color in bands:
        a, b = x(start), x(end)
        d.rectangle([a, TOP, b, BOTTOM], fill=color)
        d.line([(a, TOP), (a, BOTTOM)], fill=PAPER, width=3)

    for start, end in spans:
        a, b = sorted((x(start), x(end)))
        mid = (a + b) / 2
        if b - a < 12:
            a, b = mid - 6, mid + 6
        a, b = max(X0, a), min(X1, b)
        mid = (a + b) / 2
        # wide spans are see-through so that the period names stay readable
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        o = ImageDraw.Draw(overlay)
        wide = b - a > 40
        o.rectangle([a, TOP - 14, b, BOTTOM + 14], fill=RED + (115 if wide else 255,),
                    outline=RED + (255,), width=6)
        o.polygon([(mid - 20, TOP - 46), (mid + 20, TOP - 46), (mid, TOP - 16)], fill=RED + (255,))
        img.paste(overlay, (0, 0), overlay)

    for start, end, name, _ in bands:
        a, b = x(start), x(end)
        for size in range(27, 19, -1):
            if name and d.textlength(name, font=font(BOLD, size)) <= b - a - 3:
                d.text(((a + b) / 2, (TOP + BOTTOM) / 2), name, font=font(BOLD, size), fill=INK, anchor="mm")
                break

    for t, text in ticks:
        f = font(BOLD, 30)
        width = d.textlength(text, font=f)
        px = x(t)
        d.line([(px, BOTTOM + 18), (px, BOTTOM + 30)], fill=MUTED, width=3)
        d.text((min(max(px - width / 2, 12), W - 12 - width), BOTTOM + 40), text, font=f, fill=MUTED)

    img.quantize(colors=64).save(path, optimize=True)


def file_name(question):
    return f"waswann-zeit-{hashlib.md5(question.encode()).hexdigest()[:8]}.png"


def illustrate(categories, folder):
    """Writes one timeline per card into folder, appends it to the answer and adds the photos."""
    here = os.path.dirname(os.path.abspath(__file__))
    photos = json.load(open(os.path.join(here, "was_war_wann_fotos.json"), encoding="utf-8"))
    placed = set()
    os.makedirs(folder, exist_ok=True)
    for old in os.listdir(folder):
        if old.startswith("waswann-zeit-"):
            os.remove(os.path.join(folder, old))
    used = set()
    result = {}
    for category, qa in categories.items():
        result[category] = []
        for question, answer in qa:
            hits = [e for e in ENTRIES if e[0] in question]
            if len(hits) != 1:
                raise SystemExit(f"Timeline entry for '{question}': {len(hits)} matches, expected 1")
            used.add(hits[0][0])
            name = file_name(question)
            draw(hits[0][1], hits[0][2], os.path.join(folder, name))
            back = f"{answer}\n\n![[{name}]]"
            front = []
            photo = [p for p in photos if p["card"] in question]
            if photo:
                (p,) = photo
                image = f"waswann-foto-{p['slug']}.jpg"
                if not os.path.isfile(os.path.join(folder, image)):
                    raise SystemExit(f"Missing picture {image}")
                by = f"{p['artist']}, " if p["artist"] else ""
                back += f"\n\n_Bild: {by}{p['license']}_"
                front = [image]
                placed.add(p["slug"])
            result[category].append((question, back, *front))
    unused = [e[0] for e in ENTRIES if e[0] not in used]
    if unused:
        raise SystemExit(f"Unused timeline entries: {unused}")
    if len(placed) != len(photos):
        raise SystemExit(f"Pictures without card: {[p['slug'] for p in photos if p['slug'] not in placed]}")
    lines = ["Bilder von Wikimedia Commons, verkleinert, teils zugeschnitten:", ""]
    lines += [f"- {p['title']}: {p['artist'] + ', ' if p['artist'] else ''}{p['license']}, {p['source']}" for p in photos]
    with open(os.path.join(os.path.dirname(folder), "Bildnachweise.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return result
