import Foundation

// Ein Eintrag in einem Regal: ein einzelnes Deck oder eine ganze Serie (zum Beispiel alle Pubquiz-Editionen),
// damit zehn Editionen nicht ein ganzes Regal füllen.
enum DiscoverEntry: Identifiable, Hashable, Sendable {
  case deck(DiscoverDeck)
  case series(DiscoverSeries, editions: [DiscoverDeck])

  var id: String {
    switch self {
    case .deck(let deck): "deck-" + deck.id
    case .series(let series, _): "series-" + series.id
    }
  }

  var decks: [DiscoverDeck] {
    switch self {
    case .deck(let deck): [deck]
    case .series(_, let editions): editions
    }
  }
}

enum DiscoverSort: String, CaseIterable, Identifiable, Sendable {
  case popular, newest, title
  var id: String { rawValue }
  var label: String {
    switch self {
    case .popular: "Beliebt"
    case .newest: "Neu"
    case .title: "A–Z"
    }
  }
}

// Die Startseite von „Entdecken“, abgeleitet aus dem Katalog: Karussell, „Neu“, Kategorien und Serien.
// Alles ist eine reine Rechnung auf den Decks, damit sie sich ohne Netz und Oberfläche testen lässt.
// Die Reihenfolge der Decks im Katalog gilt als „beliebt“: sie wird von Hand gepflegt.
struct DiscoverShelves: Sendable {
  var decks: [DiscoverDeck]  // schon nach Sprache gefiltert
  var categories: [DiscoverCategory]
  var series: [DiscoverSeries]

  static let newLimit = 10
  static let newWindowDays = 14

  // Ohne Kategorien im Katalog (alte Kataloge) gibt es keine Startseite, nur die Liste.
  var hasHome: Bool { !visibleCategories.isEmpty }

  // Kategorien, in denen mindestens zwei Decks liegen; eine mit einem einzigen Deck wirkt leer.
  var visibleCategories: [DiscoverCategory] {
    categories.filter { category in
      decks.filter { $0.categoryIDs.contains(category.id) }.count >= 2
    }
  }

  var featured: [DiscoverDeck] { decks.filter(\.isFeatured) }

  // Decks, die in keiner sichtbaren Kategorie liegen; sie bekommen ein eigenes Regal, damit keins verloren geht.
  var others: [DiscoverDeck] {
    let visible = Set(visibleCategories.map(\.id))
    return decks.filter { deck in !deck.categoryIDs.contains(where: visible.contains) }
  }

  // Die jüngsten Decks: alles, was höchstens zwei Wochen vor dem neuesten Deck erschienen ist.
  var newEntries: [DiscoverEntry] {
    let dated = decks.compactMap { deck in Self.date(deck.added).map { (deck, $0) } }
    guard let newest = dated.map(\.1).max() else { return [] }
    let cutoff = newest.addingTimeInterval(-Double(Self.newWindowDays) * 86_400)
    let recent = dated.enumerated().filter { $0.element.1 >= cutoff }
      .sorted { ($0.element.1, $1.offset) > ($1.element.1, $0.offset) }.map(\.element.0)
    // Von einer Serie zählt nur die jüngste Edition, sonst füllen zehn Ausgaben das Regal.
    var seen = Set<String>()
    var result: [DiscoverEntry] = []
    for deck in recent {
      if let id = deck.series {
        let newestEdition = recent.filter { $0.series == id }.max { ($0.seriesOrder ?? 0) < ($1.seriesOrder ?? 0) }
        guard deck.id == newestEdition?.id, seen.insert(id).inserted else { continue }
      }
      result.append(.deck(deck))
    }
    return Array(result.prefix(Self.newLimit))
  }

  func decks(in category: DiscoverCategory) -> [DiscoverDeck] {
    decks.filter { $0.categoryIDs.contains(category.id) }
  }

  func entries(in category: DiscoverCategory, sort: DiscoverSort = .popular) -> [DiscoverEntry] {
    entries(for: decks(in: category), sort: sort)
  }

  // Gruppiert Editionen zu einer Serie; die Serie steht dort, wo ihre erste Edition stand.
  func entries(for decks: [DiscoverDeck], sort: DiscoverSort = .popular) -> [DiscoverEntry] {
    var entries: [DiscoverEntry] = []
    var placed = Set<String>()
    for deck in decks {
      guard let id = deck.series, let series = series.first(where: { $0.id == id }) else {
        entries.append(.deck(deck))
        continue
      }
      let editions = decks.filter { $0.series == id }.sorted { ($0.seriesOrder ?? 0) < ($1.seriesOrder ?? 0) }
      if editions.count < 2 {
        entries.append(.deck(deck))
      } else if placed.insert(id).inserted {
        entries.append(.series(series, editions: editions))
      }
    }
    switch sort {
    case .popular: return entries
    case .newest:
      return entries.enumerated().sorted {
        (newestDate($0.element), $1.offset) > (newestDate($1.element), $0.offset)
      }.map(\.element)
    case .title:
      return entries.sorted { title($0).localizedStandardCompare(title($1)) == .orderedAscending }
    }
  }

  func editions(of series: DiscoverSeries) -> [DiscoverDeck] {
    decks.filter { $0.series == series.id }.sorted { ($0.seriesOrder ?? 0) < ($1.seriesOrder ?? 0) }
  }

  // Serien, die mindestens zwei Editionen haben, für ein eigenes Regal.
  var visibleSeries: [DiscoverSeries] { series.filter { editions(of: $0).count >= 2 } }

  func category(_ id: String) -> DiscoverCategory? { categories.first { $0.id == id } }

  // Die Hauptkategorie eines Decks, falls sie im Katalog bekannt ist.
  func mainCategory(of deck: DiscoverDeck) -> DiscoverCategory? {
    deck.categoryIDs.lazy.compactMap { category($0) }.first
  }

  private func title(_ entry: DiscoverEntry) -> String {
    switch entry {
    case .deck(let deck): deck.title
    case .series(let series, _): series.title
    }
  }

  private func newestDate(_ entry: DiscoverEntry) -> Date {
    entry.decks.compactMap { Self.date($0.added) }.max() ?? .distantPast
  }

  private static func date(_ text: String?) -> Date? {
    guard let text else { return nil }
    let formatter = ISO8601DateFormatter()
    formatter.formatOptions = [.withFullDate]
    return formatter.date(from: text)
  }
}
