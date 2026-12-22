"""Batch Wikimedia photo pipeline: Wikipedia title -> lead image -> licence check -> resized JPEG.

Uses batched API calls (40 titles per request) so only the image downloads need to be throttled.
Only public domain, CC0, CC BY and CC BY-SA images are accepted.
"""
import hashlib
import os
import re
import time
import urllib.parse

from PIL import Image
from wm import CACHE, clean, fetch, get_json

OK = re.compile(r"^(public domain|pd[- ]|cc0|cc[- ]by|attribution|no restrictions)", re.I)


def _chunks(items, n):
    for i in range(0, len(items), n):
        yield items[i : i + n]


def _key(parts):
    return hashlib.md5("|".join(parts).encode()).hexdigest()[:12]


def lead_files(titles, lang="en"):
    """{title: commons file name or None}"""
    result = {}
    for chunk in _chunks(titles, 40):
        q = urllib.parse.urlencode(
            dict(action="query", prop="pageimages", piprop="name", titles="|".join(chunk), redirects=1, format="json")
        )
        data = get_json(f"https://{lang}.wikipedia.org/w/api.php?{q}", f"pi-{lang}-{_key(chunk)}.json")["query"]
        alias = {t: t for t in chunk}
        for n in data.get("normalized", []):
            alias[n["from"]] = n["to"]
        for r in data.get("redirects", []):
            for k, v in list(alias.items()):
                if v == r["from"]:
                    alias[k] = r["to"]
        by_title = {p["title"]: p for p in data["pages"].values()}
        for t in chunk:
            page = by_title.get(alias.get(t, t))
            result[t] = page.get("pageimage") if page else None
        time.sleep(0.5)
    return result


def file_infos(files, width=960):
    """{file name: imageinfo dict}"""
    result = {}
    for chunk in _chunks(files, 30):
        titles = "|".join("File:" + f for f in chunk)
        q = urllib.parse.urlencode(
            dict(
                action="query", titles=titles, redirects=1, prop="imageinfo", iiprop="url|extmetadata",
                iiurlwidth=width, format="json", iiextmetadatafilter="LicenseShortName|Artist",
            )
        )
        data = get_json("https://commons.wikimedia.org/w/api.php?" + q, f"fi-{width}-{_key(chunk)}.json")["query"]
        alias = {"File:" + f: "File:" + f for f in chunk}
        for n in data.get("normalized", []):
            alias[n["from"]] = n["to"]
        for r in data.get("redirects", []):
            for k, v in list(alias.items()):
                if v == r["from"]:
                    alias[k] = r["to"]
        by_title = {p["title"]: p for p in data["pages"].values()}
        for f in chunk:
            page = by_title.get(alias.get("File:" + f))
            if page and page.get("imageinfo"):
                result[f] = page["imageinfo"][0]
        time.sleep(0.5)
    return result


def fetch_photos(entries, out_dir, prefix, max_side=800, lang="en", log=print):
    """entries: list of dicts with 'title' (Wikipedia) and 'slug'. Adds 'photo' (file name), 'credit', 'source'.
    Entries without a usable free image are dropped; returns (kept, skipped)."""
    titles = [e["title"] for e in entries]
    leads = lead_files(titles, lang)
    leads.update({e["title"]: e["file"].replace(" ", "_") for e in entries if e.get("file")})  # chosen by hand
    files = sorted({f for f in leads.values() if f})
    infos = file_infos(files)
    os.makedirs(out_dir, exist_ok=True)
    kept, skipped = [], []
    for e in entries:
        f = leads.get(e["title"])
        info = infos.get(f) if f else None
        if not info:
            skipped.append((e["title"], "no commons lead image"))
            continue
        lic = info["extmetadata"].get("LicenseShortName", {}).get("value", "")
        if not OK.match(lic):
            skipped.append((e["title"], f"licence {lic!r}"))
            continue
        raw = os.path.join(CACHE, "ph-" + hashlib.md5(f.encode()).hexdigest()[:16])
        try:
            fetch(info.get("thumburl") or info["url"], raw)
        except Exception as ex:
            skipped.append((e["title"], f"download {ex}"))
            continue
        time.sleep(0.8)
        name = f"{prefix}-{e['slug']}.jpg"
        im = Image.open(raw).convert("RGB")
        if e.get("crop"):  # fractions (left, top, right, bottom)
            im = im.crop([round(c * s) for c, s in zip(e["crop"], im.size * 2)])
        im.thumbnail((max_side, max_side), Image.LANCZOS)
        im.save(os.path.join(out_dir, name), "JPEG", quality=80, optimize=True, progressive=True)
        artist = clean(info["extmetadata"].get("Artist", {}).get("value", ""))
        pd = lic.lower().startswith(("public domain", "pd", "cc0"))
        e = dict(e, photo=name, lic=lic, artist=artist, pd=pd, source=info["descriptionurl"])
        e["credit"] = f"Foto: {artist + ', ' if artist and not pd else ''}{lic}, Wikimedia Commons"
        kept.append(e)
        log(f"  ok {e['title']} ({lic})")
    return kept, skipped
