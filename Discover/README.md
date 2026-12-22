# Discover: Decks für den Tab „Entdecken“

Alles in diesem Ordner liegt im öffentlichen Repository, und die App lädt es von dort
(`https://raw.githubusercontent.com/JanSirPROXx/StudyCraft/main/Discover/…`). Wer in der App ein Deck lädt, bekommt einen
normalen Ordner mit Markdown-Dateien und Bildern in seinem Lernordner. Ein neues Deck erscheint, sobald es auf `main` liegt;
die App muss dafür nicht neu veröffentlicht werden.

```
Discover/
  catalog.json            erzeugt von tools/build_catalog.py, das liest die App
  categories.json         Kategorien (Titel, SF-Symbol, Farbe) und Serien für die Entdecken-Startseite
  decks/<deck-id>/
    deck.json             Titel, Untertitel, Beschreibung, Sprache, Tags, Ordnername, Reihenfolge
    thumbnail.jpg         Vorschaubild 16:9 (800 × 450), wird nicht ins Deck kopiert
    <Unterdeck>/*.md      Karten, genau wie im Lernordner (Unterordner = Unterdecks)
    Bilder/*.png|jpg      Bilder, in den Karten als ![[datei.png]] eingebunden
  tools/                  Skripte, die die mitgelieferten Decks erzeugen
```

## Ein neues Deck hinzufügen

1. Ordner `decks/<deck-id>/` anlegen (`deck-id` nur aus a–z, 0–9 und „-“).
2. Karten als Markdown-Dateien ablegen (Format siehe [README](../README.md)). Bilder bekommen **eindeutige Dateinamen**
   (zum Beispiel `map-ch.png`), weil die App sie im Lernordner über den Dateinamen findet.
3. `deck.json` schreiben:

   ```json
   {
     "order": 6,
     "title": "Mein Deck",
     "subtitle": "Eine Zeile",
     "description": "Ein bis drei Sätze.",
     "language": "de",
     "tags": ["Thema"],
     "folderName": "Mein Deck",
     "revision": 1,
     "thumbnail": "thumbnail.jpg",
     "categories": ["geografie"],
     "added": "2026-11-27"
   }
   ```

   `categories` nennt Kategorie-IDs aus `categories.json` (die erste ist die Hauptkategorie, mindestens eine ist Pflicht).
   Optional: `series` und `seriesOrder` gruppieren Editionen zu einer Serie (ID aus `categories.json`), `featured: true` bringt
   das Deck ins Karussell oben auf der Startseite. `added` bestimmt, wie lange es unter „Neu“ steht. Das Skript meldet
   unbekannte Kategorien oder Serien als Fehler. Die App blendet Kategorien mit weniger als zwei Decks aus; deren Decks erscheinen unter „Weitere Decks“. Ältere
   App-Versionen ignorieren die neuen Felder und zeigen weiter die einfache Liste.
   **Rangliste:** Das Quiz kann Ergebnisse an eine Game-Center-Rangliste melden, ganz ohne eigenen Server. Apple verlangt, dass
   jede Rangliste zuerst in App Store Connect angelegt wird. `python3 -I Discover/tools/leaderboards.py` listet die nötigen
   Kennungen und Namen (eine pro Deck); nach dem Anlegen schreibt `--apply` das Feld `leaderboard` in die `deck.json`. Ohne
   dieses Feld läuft das Quiz normal, nur ohne Rang. Gewertet werden Runden mit 20 Fragen und allen Themen.
4. Ein Vorschaubild `thumbnail.jpg` (16:9) in den Deck-Ordner legen.
5. Den Katalog neu erzeugen und prüfen:

   ```bash
   python3 -I Discover/tools/build_catalog.py
   ```

   Das Skript listet alle Dateien, zählt die Karten, prüft alle `![[bild]]`-Verweise und schreibt `catalog.json`.
6. Lokal in der App testen, bevor es hochgeladen wird (Debug-Build):

   ```
   -StudyCraftRoot <leerer Ordner> -StudyCraftDiscoverBase file:///…/StudyCraft/Discover/
   ```

Erlaubt sind nur Markdown-Dateien und Bilder (`png`, `jpg`, `jpeg`, `gif`, `webp`, `heic`). Die App lehnt Katalogeinträge mit
unsicheren Pfaden (`..`, absolute Pfade, versteckte Dateien) oder anderen Dateitypen ab.

## Lizenzen und Quellen

- Karten und Texte wurden für StudyCraft verfasst.
- Landkarten sind aus [Natural Earth](https://www.naturalearthdata.com/) gezeichnet (gemeinfrei), die Seen der Schweiz-Karten stammen aus OpenStreetMap (© OpenStreetMap-Mitwirkende, ODbL). Flaggen: flagcdn.com.
- Kantonswappen und Porträts stammen von Wikimedia Commons. Es werden nur gemeinfreie Bilder und solche unter
  Creative-Commons-Lizenzen (CC0, CC BY, CC BY-SA) verwendet; Urheber und Lizenz stehen im Deck in `Credits.md` bzw.
  `Bildnachweise.md` und auf den Karten.

## Werkzeuge

`tools/` enthält die Skripte, die die mitgelieferten Decks erzeugt haben (Python 3 mit Pillow und numpy):

| Skript | Erzeugt |
|---|---|
| `gen_geography.py` | Capitals of the World, Countries on the Map (Karten aus Natural Earth, `ne_10m_admin_0_countries.geojson`) |
| `gen_switzerland.py` | Schweiz – Allgemeinwissen (Kantonskarten aus `ne_10m_admin_1_states_provinces.geojson`, Wappen von Wikimedia) |
| `gen_swiss_map.py` | Schweiz auf der Karte (Seen aus OpenStreetMap über die Overpass-API, `swissgeo.py`, Daten in `swiss_map_data.py`) |
| `gen_persons.py` | Famous Persons (Wikipedia-Titelbilder mit Lizenzprüfung) |
| `gen_women.py` | Historische Frauen (Daten und Texte in `women_data.py`, Porträts über `wmphotos.py`) |
| `gen_photo_decks.py` | Sehenswürdigkeiten der Welt und Seltene Tiere (Daten in `landmarks_data.py`, `animals_data.py`; Fotos über `wmphotos.py`) |
| `gen_flags.py` | Flaggen der Welt (Bilder von flagcdn.com, Namen in `countries_de.py`) |
| `gen_cs.py` | 100 Computer Science Questions |
| `gen_text_decks.py` | Pubquiz-Editionen, Geschichte und Erfindungen (Daten in `pubquiz_NN.py`, `history_data.py`) |
| `gen_topic_decks.py` | Themen-Decks mit Infotext, zum Beispiel Das 20. Jahrhundert, Weltraum oder Periodensystem (Daten in `topics/`) |
| `gen_thumbnails.py` | Vorschaubilder |
| `new_pubquiz_edition.py` | legt eine neue Pubquiz-Woche an |
| `build_catalog.py` | `catalog.json` |

## Jede Woche eine Pubquiz-Edition

```bash
python3 -I Discover/tools/new_pubquiz_edition.py 2      # legt pubquiz_02.py und den Deck-Ordner an
# Fragen in Discover/tools/pubquiz_02.py eintragen, dann:
PUBQUIZ=pubquiz_02 python3 -I Discover/tools/gen_text_decks.py pubquiz
python3 -I Discover/tools/gen_thumbnails.py pubquiz       # Vorschaubild (Nummer anpassen)
python3 -I Discover/tools/build_catalog.py
```

Jede Edition ist ein eigenes Deck (die App aktualisiert bereits geladene Decks nicht), sie erscheint in „Entdecken“, sobald sie auf `main` liegt.

Die Natural-Earth-Dateien liegen nicht im Repository; die Skripte lesen sie über die Umgebungsvariablen `NE_COUNTRIES` und
`NE_ADMIN1`. Bilder von Wikimedia werden in `WM_CACHE` zwischengespeichert.
