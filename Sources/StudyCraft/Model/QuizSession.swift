import Observation
import SwiftUI

// Die gespielten Runden, in einer kleinen Datei im Programmordner des Geräts (nicht im Lernordner: sie
// gehören zu diesem Gerät und zum Spieler, nicht zu den Decks).
@MainActor @Observable
final class QuizHistoryStore {
  private(set) var history: QuizHistory
  @ObservationIgnored private let url: URL?

  nonisolated static var defaultURL: URL? {
    FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask).first?
      .appendingPathComponent("StudyCraft", isDirectory: true)
      .appendingPathComponent("quiz-results.json")
  }

  // Ohne Adresse bleibt alles im Speicher (für Tests).
  init(url: URL? = QuizHistoryStore.defaultURL) {
    self.url = url
    if let url, let data = try? Data(contentsOf: url),
      let loaded = try? JSONDecoder.quiz.decode(QuizHistory.self, from: data)
    {
      history = loaded
    } else {
      history = QuizHistory()
    }
  }

  func add(_ result: QuizResult) {
    history.add(result)
    save()
  }

  private func save() {
    guard let url else { return }
    do {
      try FileManager.default.createDirectory(
        at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
      try JSONEncoder.quiz.encode(history).write(to: url, options: .atomic)
    } catch {
      // Ein verlorenes Ergebnis ist kein Grund, das Quiz zu unterbrechen.
    }
  }
}

extension JSONEncoder {
  fileprivate static var quiz: JSONEncoder {
    let encoder = JSONEncoder()
    encoder.dateEncodingStrategy = .iso8601
    return encoder
  }
}

extension JSONDecoder {
  fileprivate static var quiz: JSONDecoder {
    let decoder = JSONDecoder()
    decoder.dateDecodingStrategy = .iso8601
    return decoder
  }
}

// Eine Quizrunde: die Fragen kommen gemischt, zu jeder sagt man nach dem Aufdecken, ob man sie gewusst hat.
// Das Quiz berührt den Lernstand nicht. Am Ende steht ein Ergebnis, das in den Verlauf wandert.
@MainActor @Observable
final class QuizSession: Identifiable {
  let id = UUID()
  let deckID: String
  let deckName: String
  private(set) var total = 0
  private(set) var correct = 0
  private(set) var answered = 0
  private(set) var streak = 0
  private(set) var bestStreak = 0
  private(set) var current: Card?
  private(set) var currentBlocks: (front: [MDBlock], back: [MDBlock]) = ([], [])
  private(set) var revealed = false  // die Antwort wurde schon einmal gezeigt: Richtig/Falsch erscheinen
  private(set) var flipTick = 0  // zählt Umdreh-Wünsche; die Kartenansicht dreht sich bei jedem
  private(set) var cardSerial = 0
  private(set) var requestedAnswer: Bool?  // Wunsch der Buttons: die Karte soll so hinausfliegen
  private(set) var requestSerial = 0
  private(set) var entryOffset: CGFloat = 0  // woher eine zurückgeholte Karte hereinfliegt
  private(set) var canUndo = false
  private(set) var result: QuizResult?
  private(set) var rankState = RankState.none
  let leaderboardID: String?  // nur gesetzt, wenn diese Runde für die Rangliste zählt

  private struct Entry {
    var card: Card
    var correct: Bool
    var spent: TimeInterval
    var streakBefore: Int
  }

  private unowned let model: AppModel
  private let pool: [Card]
  private let length: QuizLength
  private var queue: [Card] = []
  private var entries: [Entry] = []
  private var shownAt = Date()

  // Beim Überlegen am Tisch darf es länger dauern; eine einzelne Frage zählt aber höchstens so lange.
  static let maxSecondsPerCard: TimeInterval = 120

  var isFinished: Bool { result != nil }
  var wrong: Int { answered - correct }
  var position: Int { min(total, answered + 1) }
  var fraction: Double { total == 0 ? 1 : Double(answered) / Double(total) }
  var wrongCards: [Card] { entries.filter { !$0.correct }.map(\.card) }

  init(
    deckID: String, deckName: String, cards: [Card], length: QuizLength, model: AppModel,
    leaderboardID: String? = nil
  ) {
    self.leaderboardID = leaderboardID
    self.deckID = deckID
    self.deckName = deckName
    self.model = model
    self.length = length
    pool = cards.filter { !$0.hidden }
    begin()
  }

  func imageResolver(for card: Card) -> ImageResolver { model.imageResolver(for: card) }

  // MARK: Ablauf

  private func begin() {
    queue = QuizPicker.pick(pool, length: length)
    total = queue.count
    correct = 0
    answered = 0
    streak = 0
    bestStreak = 0
    entries = []
    canUndo = false
    entryOffset = 0
    result = nil
    rankState = .none
    if queue.isEmpty { finish() } else { show(queue.removeFirst()) }
  }

  // Noch eine Runde mit denselben Einstellungen und neu gemischten Fragen.
  func restart() { begin() }

  func flip() {
    guard current != nil else { return }
    flipTick += 1
    revealed = true
  }

  // Die Buttons bitten die Karte, in diese Richtung hinauszufliegen; danach ruft sie `answer` auf.
  func request(correct: Bool) {
    guard current != nil, revealed else { return }
    requestedAnswer = correct
    requestSerial += 1
  }

  func answer(correct isCorrect: Bool) {
    guard let card = current, result == nil else { return }
    let spent = min(Date().timeIntervalSince(shownAt), Self.maxSecondsPerCard)
    entries.append(Entry(card: card, correct: isCorrect, spent: spent, streakBefore: streak))
    answered += 1
    if isCorrect {
      correct += 1
      streak += 1
      bestStreak = max(bestStreak, streak)
    } else {
      streak = 0
    }
    canUndo = true
    entryOffset = 0
    if queue.isEmpty { finish() } else { show(queue.removeFirst()) }
  }

  // Die letzte Antwort zurücknehmen; die Karte kommt noch einmal. Nach der letzten Frage geht das nicht mehr.
  func undo() {
    guard result == nil, let entry = entries.popLast() else { return }
    canUndo = !entries.isEmpty
    answered -= 1
    if entry.correct { correct -= 1 }
    streak = entry.streakBefore
    if let current { queue.insert(current, at: 0) }
    entryOffset = entry.correct ? 700 : -700
    show(entry.card)
  }

  private func finish() {
    show(nil)
    canUndo = false
    var topics: [String: TopicScore] = [:]
    for entry in entries {
      var score = topics[entry.card.deckID] ?? TopicScore()
      score.total += 1
      if entry.correct { score.correct += 1 }
      topics[entry.card.deckID] = score
    }
    let finished = QuizResult(
      deckID: deckID, deckName: deckName, date: Date(), total: total, correct: correct,
      seconds: entries.reduce(0) { $0 + $1.spent }, wrongCardIDs: wrongCards.map(\.id),
      topics: topics, ranked: leaderboardID != nil)
    if total > 0 { model.quizHistory.add(finished) }
    result = finished
    report(finished)
  }

  // Sendet das Ergebnis an die Rangliste und zeigt danach den Rang. Eine neue Runde macht eine späte Antwort ungültig.
  private func report(_ finished: QuizResult) {
    guard let leaderboardID, finished.total == QuizRanking.length else { return }
    rankState = .loading
    Task { @MainActor in
      let state = await model.scoreOutbox.report(score: finished.correct, leaderboardID: leaderboardID)
      if result?.id == finished.id { rankState = state }
    }
  }

  private func show(_ card: Card?) {
    revealed = false
    current = card
    cardSerial += 1
    shownAt = Date()
    if let card {
      currentBlocks = (MarkdownParser.parse(card.front), MarkdownParser.parse(card.back))
    } else {
      currentBlocks = ([], [])
    }
  }
}
