"""Swiss lakes from OpenStreetMap (Overpass API) as polygons for mapkit.

Data: (c) OpenStreetMap contributors, ODbL (https://www.openstreetmap.org/copyright).
"""
import json
import math
import os
import subprocess

import numpy as np
from mapkit import Poly

QUERY = """[out:json][timeout:180];
(
 relation["natural"="water"]["water"="lake"]["name"](45.75,5.9,47.85,10.55);
 way["natural"="water"]["water"="lake"]["name"](45.75,5.9,47.85,10.55);
);
out geom;
"""


def fetch(path):
    if os.path.exists(path):
        return
    qf = path + ".q"
    open(qf, "w").write(QUERY)
    for url in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"):
        code = subprocess.run(
            ["curl", "-s", "-m", "200", "-A", "StudyCraftDeckBuilder/1.0 (educational flashcards)", "--data-urlencode",
             f"data@{qf}", url, "-o", path, "-w", "%{http_code}"], capture_output=True, text=True
        ).stdout
        if code == "200":
            return
    raise RuntimeError("Overpass unavailable")


def _assemble(ways):
    """Join way point lists into closed rings."""
    ways = [list(w) for w in ways if len(w) > 1]
    rings = []
    while ways:
        ring = ways.pop(0)
        changed = True
        while changed and ring[0] != ring[-1]:
            changed = False
            for i, w in enumerate(ways):
                if w[0] == ring[-1]:
                    ring += w[1:]
                elif w[-1] == ring[-1]:
                    ring += w[::-1][1:]
                elif w[-1] == ring[0]:
                    ring = w[:-1] + ring
                elif w[0] == ring[0]:
                    ring = w[::-1][:-1] + ring
                else:
                    continue
                ways.pop(i)
                changed = True
                break
        if ring[0] == ring[-1] and len(ring) > 3:
            rings.append(ring)
    return rings


def area_km2(ring):
    pts = np.array(ring)
    lat = pts[:, 1].mean()
    x = pts[:, 0] * 111.32 * math.cos(math.radians(lat))
    y = pts[:, 1] * 110.57
    return abs(0.5 * np.dot(x, np.roll(y, 1)) - 0.5 * np.dot(y, np.roll(x, 1)))


def load_lakes(path):
    """Returns {osm key ('relation 123' / 'way 456'): dict(name, rings=[...], area)}."""
    data = json.load(open(path))
    lakes = {}
    for e in data["elements"]:
        tags = e.get("tags", {})
        name = tags.get("name:de") or tags.get("name")
        if e["type"] == "way":
            ways = [[(p["lon"], p["lat"]) for p in e["geometry"]]]
        else:
            ways = [
                [(p["lon"], p["lat"]) for p in m["geometry"]]
                for m in e.get("members", []) if m.get("role") == "outer" and m.get("geometry")
            ]
        rings = _assemble(ways)
        if not rings:
            continue
        lakes[f"{e['type']} {e['id']}"] = dict(name=name, rings=rings, area=sum(area_km2(r) for r in rings))
    return lakes


def polys_for(lakes, key, keys):
    return [Poly(key, r, []) for k in keys for r in lakes[k]["rings"]]
