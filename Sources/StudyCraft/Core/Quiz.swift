import CoreGraphics
import Foundation

// Der Quiz-Modus: eine Runde mit einer festen Zahl Fragen, bei der es nicht ums Lernen geht, sondern ums
// Punktesammeln. Alles hier ist reine Rechnung (ohne Oberfläche), damit es sich testen lässt.

// Wie viele Fragen eine Runde hat.
enum QuizLength: Hashable, Identifiable, Sendable {
  case count(Int)
  case all

  static let presets = [10, 20, 50]

  var id: String {
    switch self {
    case .count(let n): "n\(n)"
    case .all: "all"
    }
  }

  var title: String {
    switch self {
    case .count(let n): "\(n)"
    case .all: "Alle"
    }
  }

  // Wie viele Fragen es wirklich sind, wenn so viele zur Verfügung stehen.
  func resolved(available: Int) -> Int {
    switch self {
    case .count(let n): min(n, available)
    case .all: available
    }
  }

  // Zahlen über dem Vorrat sind sinnlos: bei 30 Fragen bleiben 10, 20 und „Alle“.
  static func options(available: Int) -> [QuizLength] {
    presets.filter { $0 < available }.map { .count($0) } + [.all]
  }
}

// Wie viele Fragen eines Themas (eines Unterordners) richtig waren; daraus entsteht später die Statistik.
struct TopicScore: Codable, Equatable, Sendable {
  var correct = 0
  var total = 0
}

struct QuizResult: Codable, Identifiable, Equatable, Sendable {
  var id = UUID()
  var deckID: String
  var deckName: String
  var date: Date
  var total: Int
  var correct: Int
  var seconds: TimeInterval
  var wrongCardIDs: [String]
  var topics: [String: TopicScore]
  var ranked: Bool? = nil  // die Runde zählte für eine Game-Center-Rangliste

  var fraction: Double { total == 0 ? 0 : Double(correct) / Double(total) }
  var percent: Int { Int((fraction * 100).rounded()) }
}

// Alle bisher gespielten Runden dieses Geräts.
struct QuizHistory: Codable, Equatable, Sendable {
  var results: [QuizResult] = []
  static let limit = 2000

  mutating func add(_ result: QuizResult) {
    results.append(result)
    if results.count > Self.limit { results.removeFirst(results.count - Self.limit) }
  }

  // Das beste frühere Ergebnis im selben Deck bei gleich vielen Fragen; nur dann sind Ergebnisse vergleichbar.
  func previousBest(for result: QuizResult) -> Int? {
    results.filter {
      $0.id != result.id && $0.deckID == result.deckID && $0.total == result.total
        && $0.date <= result.date
    }.map(\.correct).max()
  }

  // Ein Rekord braucht ein früheres Ergebnis, das übertroffen wird; beim ersten Mal gibt es keinen.
  func isRecord(_ result: QuizResult) -> Bool {
    guard let best = previousBest(for: result) else { return false }
    return result.correct > best
  }

  // Das beste Ergebnis eines Decks, gemessen am Anteil der richtigen Antworten.
  func best(deckID: String) -> QuizResult? {
    results.filter { $0.deckID == deckID && $0.total > 0 }
      .max { ($0.fraction, $0.total) < ($1.fraction, $1.total) }
  }
}

enum QuizPicker {
  // Die Fragen einer Runde: gemischt, ausgeblendete Karten und doppelte Ids fallen weg.
  static func pick<G: RandomNumberGenerator>(
    _ cards: [Card], length: QuizLength, using generator: inout G
  ) -> [Card] {
    var seen = Set<String>()
    let usable = cards.filter { !$0.hidden && seen.insert($0.id).inserted }
    let byID = Dictionary(usable.map { ($0.id, $0) }, uniquingKeysWith: { first, _ in first })
    let order = SmartShuffle.order(usable.map(\.id), avoiding: nil, using: &generator)
    return order.prefix(length.resolved(available: usable.count)).compactMap { byID[$0] }
  }

  static func pick(_ cards: [Card], length: QuizLength) -> [Card] {
    var generator = SystemRandomNumberGenerator()
    return pick(cards, length: length, using: &generator)
  }
}

// Ob eine Wischgeste eine Antwort ist, und welche: nach rechts „richtig“, nach links „falsch“. Wie beim Lernen
// genügt ein weites Ziehen oder ein schneller Wisch.
enum QuizSwipe {
  static func answer(dx: CGFloat, predicted: CGFloat) -> Bool? {
    let armed = abs(dx) >= SwipeRule.trigger
    let flick =
      abs(predicted) >= SwipeRule.flickDistance && abs(dx) >= 24 && (predicted > 0) == (dx > 0)
    guard armed || flick else { return nil }
    return dx > 0
  }
}
