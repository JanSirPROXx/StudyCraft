import XCTest

@testable import StudyCraft

// Ein Zufallsgenerator mit festem Start, damit die Mischung in Tests wiederholbar ist.
private struct SeededGenerator: RandomNumberGenerator {
  var state: UInt64
  mutating func next() -> UInt64 {
    state &+= 0x9E37_79B9_7F4A_7C15
    var z = state
    z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
    z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
    return z ^ (z >> 31)
  }
}

private func makeCard(_ n: Int, deck: String = "Quiz", hidden: Bool = false) -> Card {
  Card(
    id: "\(deck)/c\(n)", deckID: deck, front: "F\(n)", back: "B\(n)",
    fileURL: URL(fileURLWithPath: "/tmp/none.md"), filePath: "\(deck)/none.md", order: n, chunk: n,
    hidden: hidden, isSingle: false)
}

final class QuizCoreTests: XCTestCase {
  func testLengthOptionsOnlyOfferSensibleSizes() {
    XCTAssertEqual(QuizLength.options(available: 100), [.count(10), .count(20), .count(50), .all])
    XCTAssertEqual(QuizLength.options(available: 20), [.count(10), .all])
    XCTAssertEqual(QuizLength.options(available: 10), [.all])
    XCTAssertEqual(QuizLength.options(available: 0), [.all])
    XCTAssertEqual(QuizLength.count(20).resolved(available: 12), 12)
    XCTAssertEqual(QuizLength.all.resolved(available: 12), 12)
  }

  func testPickerTakesRequestedCountWithoutDuplicates() {
    var generator = SeededGenerator(state: 7)
    let cards = (0..<30).map { makeCard($0) } + [makeCard(3)]  // eine doppelte Id
    let picked = QuizPicker.pick(cards, length: .count(10), using: &generator)
    XCTAssertEqual(picked.count, 10)
    XCTAssertEqual(Set(picked.map(\.id)).count, 10)
  }

  func testPickerSkipsHiddenCardsAndCapsAtAvailable() {
    var generator = SeededGenerator(state: 1)
    let cards = (0..<5).map { makeCard($0) } + [makeCard(9, hidden: true)]
    let picked = QuizPicker.pick(cards, length: .all, using: &generator)
    XCTAssertEqual(picked.count, 5)
    XCTAssertFalse(picked.contains { $0.hidden })
    XCTAssertEqual(QuizPicker.pick(cards, length: .count(50), using: &generator).count, 5)
  }

  func testSwipeAnswerNeedsDistanceOrFlick() {
    XCTAssertNil(QuizSwipe.answer(dx: 30, predicted: 40))
    XCTAssertEqual(QuizSwipe.answer(dx: SwipeRule.trigger, predicted: 0), true)
    XCTAssertEqual(QuizSwipe.answer(dx: -SwipeRule.trigger - 10, predicted: -50), false)
    XCTAssertEqual(QuizSwipe.answer(dx: 40, predicted: SwipeRule.flickDistance + 1), true)
    // Ein Wisch, der gegen die Zugrichtung vorausberechnet wird, zählt nicht.
    XCTAssertNil(QuizSwipe.answer(dx: 40, predicted: -SwipeRule.flickDistance - 1))
  }

  func testRecordNeedsEarlierComparableResult() {
    func result(_ correct: Int, total: Int = 20, deck: String = "A", at seconds: TimeInterval) -> QuizResult {
      QuizResult(
        deckID: deck, deckName: deck, date: Date(timeIntervalSince1970: seconds), total: total,
        correct: correct, seconds: 60, wrongCardIDs: [], topics: [:])
    }
    var history = QuizHistory()
    let first = result(12, at: 1)
    history.add(first)
    XCTAssertFalse(history.isRecord(first), "das erste Ergebnis ist kein Rekord")

    let better = result(15, at: 2)
    history.add(better)
    XCTAssertTrue(history.isRecord(better))
    XCTAssertEqual(history.previousBest(for: better), 12)

    let same = result(15, at: 3)
    history.add(same)
    XCTAssertFalse(history.isRecord(same), "gleich gut ist kein Rekord")

    let otherLength = result(20, total: 10, at: 4)
    history.add(otherLength)
    XCTAssertFalse(history.isRecord(otherLength), "andere Rundenlänge ist nicht vergleichbar")
    XCTAssertEqual(history.best(deckID: "A")?.correct, 20)
  }

  func testHistoryKeepsOnlyTheLatestResults() {
    var history = QuizHistory()
    for n in 0..<(QuizHistory.limit + 5) {
      history.add(
        QuizResult(
          deckID: "A", deckName: "A", date: Date(timeIntervalSince1970: Double(n)), total: 1,
          correct: 1, seconds: 1, wrongCardIDs: [], topics: [:]))
    }
    XCTAssertEqual(history.results.count, QuizHistory.limit)
    XCTAssertEqual(history.results.first?.date, Date(timeIntervalSince1970: 5))
  }
}

@MainActor
final class QuizSessionTests: XCTestCase {
  private var models: [AppModel] = []  // die Sitzung hält ihr Modell nur lose, es muss leben

  private func session(cards: [Card], length: QuizLength = .all) -> (QuizSession, QuizHistoryStore) {
    let store = QuizHistoryStore(url: nil)
    let model = AppModel(quizHistory: store)
    models.append(model)
    return (QuizSession(deckID: "Quiz", deckName: "Quiz", cards: cards, length: length, model: model), store)
  }

  func testPlayingARoundProducesAResult() throws {
    let cards = (0..<4).map { makeCard($0, deck: "Quiz/Thema\($0 % 2)") }
    let (quiz, store) = session(cards: cards)
    XCTAssertEqual(quiz.total, 4)
    XCTAssertEqual(quiz.position, 1)

    quiz.answer(correct: true)
    quiz.answer(correct: true)
    quiz.answer(correct: false)
    XCTAssertFalse(quiz.isFinished)
    quiz.answer(correct: true)

    let result = try XCTUnwrap(quiz.result)
    XCTAssertEqual(result.correct, 3)
    XCTAssertEqual(result.total, 4)
    XCTAssertEqual(result.wrongCardIDs.count, 1)
    XCTAssertEqual(result.topics.values.map(\.total).reduce(0, +), 4)
    XCTAssertEqual(result.topics.values.map(\.correct).reduce(0, +), 3)
    XCTAssertEqual(quiz.bestStreak, 2)
    XCTAssertNil(quiz.current)
    XCTAssertEqual(store.history.results, [result])
  }

  func testUndoRestoresScoreStreakAndCard() {
    let (quiz, _) = session(cards: (0..<5).map { makeCard($0) })
    let first = quiz.current
    quiz.answer(correct: true)
    quiz.answer(correct: true)
    XCTAssertEqual(quiz.streak, 2)
    let second = quiz.current

    quiz.undo()
    XCTAssertEqual(quiz.correct, 1)
    XCTAssertEqual(quiz.streak, 1)
    XCTAssertEqual(quiz.answered, 1)
    XCTAssertNotEqual(quiz.current?.id, second?.id, "die zurückgeholte Karte ist die vorige")

    quiz.undo()
    XCTAssertEqual(quiz.current?.id, first?.id)
    XCTAssertEqual(quiz.correct, 0)
    XCTAssertFalse(quiz.canUndo)
  }

  func testNoUndoAfterTheLastQuestion() {
    let (quiz, store) = session(cards: [makeCard(0)])
    quiz.answer(correct: true)
    XCTAssertTrue(quiz.isFinished)
    quiz.undo()
    XCTAssertEqual(quiz.result?.correct, 1)
    XCTAssertEqual(store.history.results.count, 1)
  }

  func testRestartStartsAFreshRoundAndKeepsHistory() {
    let (quiz, store) = session(cards: (0..<3).map { makeCard($0) })
    while !quiz.isFinished { quiz.answer(correct: false) }
    quiz.restart()
    XCTAssertFalse(quiz.isFinished)
    XCTAssertEqual(quiz.answered, 0)
    XCTAssertEqual(quiz.total, 3)
    XCTAssertNotNil(quiz.current)
    XCTAssertEqual(store.history.results.count, 1)
  }

  func testRevealIsRequiredBeforeButtonsAnswer() {
    let (quiz, _) = session(cards: [makeCard(0), makeCard(1)])
    quiz.request(correct: true)
    XCTAssertEqual(quiz.requestSerial, 0, "vor dem Aufdecken gibt es keine Antwort")
    quiz.flip()
    quiz.request(correct: true)
    XCTAssertEqual(quiz.requestSerial, 1)
  }

  func testEmptyDeckFinishesWithoutSavingAResult() {
    let (quiz, store) = session(cards: [])
    XCTAssertTrue(quiz.isFinished)
    XCTAssertTrue(store.history.results.isEmpty)
  }

  func testHistoryRoundTripsThroughFile() throws {
    let url = FileManager.default.temporaryDirectory
      .appendingPathComponent("quiz-\(UUID().uuidString)/results.json")
    defer { try? FileManager.default.removeItem(at: url.deletingLastPathComponent()) }
    let store = QuizHistoryStore(url: url)
    let model = AppModel(quizHistory: store)
    models.append(model)
    let quiz = QuizSession(
      deckID: "Quiz", deckName: "Quiz", cards: [makeCard(0)], length: .all, model: model)
    quiz.answer(correct: true)

    let reloaded = QuizHistoryStore(url: url)
    XCTAssertEqual(reloaded.history.results.count, 1)
    XCTAssertEqual(reloaded.history.results.first?.correct, 1)
    XCTAssertEqual(reloaded.history.results.first?.id, store.history.results.first?.id)
  }
}
