"""Generates the deck "Schweiz auf der Karte" (German): lakes, mountains, passes and towns on a map.

Usage: NE_COUNTRIES=... NE_ADMIN1=... OSM_LAKES=.../lakes.json python3 -I gen_swiss_map.py
Map data: Natural Earth (public domain), lakes (c) OpenStreetMap contributors (ODbL).
"""
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapkit
import swissgeo
from mapkit import Poly, View, load_polys, render, save_png
from swiss_map_data import LAKES, MOUNTAINS, PASSES, TOWNS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "decks", "schweiz-auf-der-karte")
LAKE_BLUE = (150, 190, 225)
CREDIT = "Kartendaten: Natural Earth (gemeinfrei), Seen © OpenStreetMap-Mitwirkende (ODbL)"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


def main():
    for sub in os.listdir(OUT) if os.path.isdir(OUT) else []:
        if sub not in ("deck.json", "thumbnail.jpg"):
            p = os.path.join(OUT, sub)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)

    neighbours = [
        p for p in load_polys(os.environ["NE_COUNTRIES"], lambda p: p["ISO_A2_EH"])
        if p.key in ("DE", "FR", "IT", "AT", "LI", "SI", "CZ", "HR", "ES", "MC", "SM", "LU", "BE", "NL", "HU")
    ]
    cantons = [c for c in load_polys(os.environ["NE_ADMIN1"], lambda p: "CH:" + p["name_de"] if p["iso_a2"] == "CH" else None) if c.key]
    lakes = swissgeo.load_lakes(os.environ["OSM_LAKES"])
    # background lakes: everything bigger than 1.5 km2 in the area
    background = [Poly("LAKE", r, []) for v in lakes.values() if v["area"] > 1.5 for r in v["rings"]]
    fills = {c.key: (222, 214, 198) for c in cantons}
    fills["LAKE"] = LAKE_BLUE
    base = neighbours + cantons

    def view_for(lat, lon, span):
        return View(lon - 1, lon + 1, lat - span / 2, lat + span / 2, pad=1, min_span=span)

    def image(name, view, pin=None, target_key=None, target_polys=()):
        polys = base + background + list(target_polys)
        img = render(view, polys, {target_key} if target_key else set(), fills=fills, ring_px=0, line=0.8, pin=pin)
        save_png(img, os.path.join(OUT, "Bilder", name), colors=64)

    # ---- lakes
    cards = []
    for i, (key, name, size, where, fact) in enumerate(LAKES, 1):
        rings = lakes[key]["rings"]
        pts = np.concatenate([np.array(r) for r in rings])
        lon0, lat0, lon1, lat1 = pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max()
        span = max((lat1 - lat0) * 2.4, (lon1 - lon0) * 0.7 * 2.4 / 1.33, 0.75)
        view = View((lon0 + lon1) / 2 - 0.5, (lon0 + lon1) / 2 + 0.5, (lat0 + lat1) / 2 - span / 2, (lat0 + lat1) / 2 + span / 2, pad=1, min_span=span)
        tkey = "TARGET_LAKE"
        image(f"see-{i:02d}.png", view, target_key=tkey, target_polys=[Poly(tkey, r, []) for r in rings])
        cards.append(
            f"![[see-{i:02d}.png]]\n\n**Welcher See ist rot markiert?**\n---\n**{name}**\n\nFläche: {size}\n\nLiegt in: {where}\n\n{fact}\n\n_{CREDIT}_"
        )
    write(os.path.join(OUT, "Seen", "Karten.md"), "@studyCraft_List\n\n" + "\n===\n".join(cards) + "\n")

    # ---- mountains
    cards = []
    for i, (name, lat, lon, h, canton, area, fact) in enumerate(MOUNTAINS, 1):
        image(f"berg-{i:02d}.png", view_for(lat, lon, 1.5), pin=(lon, lat))
        cards.append(
            f"![[berg-{i:02d}.png]]\n\n**Welcher Berg liegt am markierten Ort?**\n---\n**{name}** ({h} m)\n\nKanton: {canton}\n\nGebiet: {area}\n\n{fact}\n\n_{CREDIT}_"
        )
    write(os.path.join(OUT, "Berge", "Karten.md"), "@studyCraft_List\n\n" + "\n===\n".join(cards) + "\n")

    # ---- passes
    cards = []
    for i, (name, lat, lon, h, connects, fact) in enumerate(PASSES, 1):
        image(f"pass-{i:02d}.png", view_for(lat, lon, 1.5), pin=(lon, lat))
        cards.append(
            f"![[pass-{i:02d}.png]]\n\n**Welcher Pass liegt am markierten Ort?**\n---\n**{name}** ({h} m)\n\nVerbindet: {connects}\n\n{fact}\n\n_{CREDIT}_"
        )
    write(os.path.join(OUT, "Pässe", "Karten.md"), "@studyCraft_List\n\n" + "\n===\n".join(cards) + "\n")

    # ---- towns
    cards = []
    for i, (name, lat, lon, canton, fact) in enumerate(TOWNS, 1):
        image(f"ort-{i:02d}.png", view_for(lat, lon, 1.3), pin=(lon, lat))
        cards.append(
            f"![[ort-{i:02d}.png]]\n\n**Welche Stadt oder welcher Ort liegt am markierten Punkt?**\n---\n**{name}**\n\nKanton: {canton}\n\n{fact}\n\n_{CREDIT}_"
        )
    write(os.path.join(OUT, "Städte und Orte", "Karten.md"), "@studyCraft_List\n\n" + "\n===\n".join(cards) + "\n")

    write(
        os.path.join(OUT, "Bildnachweise.md"),
        "Kartendaten: Natural Earth (gemeinfrei), https://www.naturalearthdata.com/\n\n"
        "Seen: © OpenStreetMap-Mitwirkende, Open Database Licence (ODbL), https://www.openstreetmap.org/copyright\n",
    )
    print(len(LAKES), len(MOUNTAINS), len(PASSES), len(TOWNS))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    main()
