import Foundation

// Beim Wechsel des Speicherorts (App ↔ Ordner in iCloud Drive) lassen sich die Decks mitnehmen.
enum StorageCopy {
  struct Summary: Equatable, Sendable {
    var copied = 0  // Decks und lose Dateien, die neu hinzugekommen sind
    var skipped = 0  // gab es am Ziel schon; bleiben dort unverändert
  }

  // Kopiert alle sichtbaren Einträge von `source` nach `destination`, ohne etwas zu überschreiben. Der
  // Lernfortschritt („_StudyCraft“) wird zusammengeführt: die Dateien dieses Geräts kommen dazu, vorhandene bleiben.
  static func copyContents(from source: URL, to destination: URL) throws -> Summary {
    let fm = FileManager.default
    try fm.createDirectory(at: destination, withIntermediateDirectories: true)
    var summary = Summary()
    let items = try fm.contentsOfDirectory(
      at: source, includingPropertiesForKeys: nil, options: [.skipsHiddenFiles])
    for item in items {
      let name = item.lastPathComponent
      let target = destination.appendingPathComponent(name)
      if name == ProgressFiles.folderName {
        try merge(item, into: target)
      } else if fm.fileExists(atPath: target.path) {
        summary.skipped += 1
      } else {
        try fm.copyItem(at: item, to: target)
        summary.copied += 1
      }
    }
    return summary
  }

  private static func merge(_ folder: URL, into target: URL) throws {
    let fm = FileManager.default
    try fm.createDirectory(at: target, withIntermediateDirectories: true)
    for item in try fm.contentsOfDirectory(
      at: folder, includingPropertiesForKeys: nil, options: [.skipsHiddenFiles])
    {
      let destination = target.appendingPathComponent(item.lastPathComponent)
      if !fm.fileExists(atPath: destination.path) { try fm.copyItem(at: item, to: destination) }
    }
  }
}
