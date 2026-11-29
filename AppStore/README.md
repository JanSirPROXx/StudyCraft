# App-Store-Material

- `Store-Texte.md` – alle Texte für App Store Connect (Deutsch), mit Zeichenlimits, plus Hinweise für die App-Prüfung
- `Datenschutz.md` – Verweis auf die Datenschutzerklärung in `docs/` (GitHub Pages, vor dem Einreichen Kontakt eintragen)
- `Screenshots/iPhone` – 1320 × 2868 px (iPhone 17 Pro Max, 6,9")
- `Screenshots/iPhone-6.3` – 1206 × 2622 px, aus den 6,9"-Screenshots verkleinert (App Store Connect verlangt dieses Format als Pflicht, 6,9" ist optional)
- `Screenshots/iPad` – 2064 × 2752 px (iPad Pro 13")

Die Screenshots stammen aus dem Simulator mit Demo-Decks (Uhr 9:41). Der Rang im Ergebnis-Screenshot ist ein Beispielwert
aus dem Debug-Schalter `-StudyCraftFakeRank 42/380`. Neu aufnehmen:
Simulator starten, `xcrun simctl status_bar <UDID> override --time 9:41 --batteryState charged --batteryLevel 100`,
Debug-App mit `-StudyCraftRoot <Ordner mit Demo-Decks>` (und je nach Bildschirm `-StudyCraftDiscoverBase`,
`-StudyCraftFakeRank`, `-StudyCraftRankedLength`) starten, `xcrun simctl io <UDID> screenshot <Datei>.png`.

Build hochladen: Xcode → Product → Archive → Distribute App → App Store Connect
(oder `xcodebuild archive` und `xcodebuild -exportArchive` mit `ExportOptions.plist`).
Version steht in `project.yml` (`MARKETING_VERSION`, `CURRENT_PROJECT_VERSION`).
