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

// MARK: Rangliste

@MainActor
private final class StubRanking: RankingService {
  var isSignedIn = true
  var failSubmit = false
  var result: LeaderboardStanding? = LeaderboardStanding(rank: 3, total: 10, score: 14)
  var submitted: [(score: Int, id: String)] = []

  func authenticate() async {}
  func submit(score: Int, to leaderboardID: String) async throws {
    if failSubmit { throw URLError(.notConnectedToInternet) }
    submitted.append((score, leaderboardID))
  }
  func standing(for leaderboardID: String) async throws -> LeaderboardStanding? { result }
  func showLeaderboard(_ leaderboardID: String) {}
}

final class RankingMathTests: XCTestCase {
  func testBeatPercentRoundsDownAndNeedsMorePlayers() {
    XCTAssertEqual(LeaderboardStanding(rank: 42, total: 380, score: 0).beatPercent, 88)
    XCTAssertEqual(LeaderboardStanding(rank: 1, total: 10, score: 0).beatPercent, 90)
    XCTAssertEqual(LeaderboardStanding(rank: 10, total: 10, score: 0).beatPercent, 0)
    XCTAssertNil(LeaderboardStanding(rank: 1, total: 1, score: 0).beatPercent)
    XCTAssertNil(LeaderboardStanding(rank: 5, total: 3, score: 0).beatPercent, "Rang über der Spielerzahl ist Unsinn")
  }

  func testOnlyTwentyQuestionsWithAllTopicsCount() {
    XCTAssertTrue(QuizRanking.counts(questions: 20, allTopics: true, hasLeaderboard: true))
    XCTAssertFalse(QuizRanking.counts(questions: 10, allTopics: true, hasLeaderboard: true))
    XCTAssertFalse(QuizRanking.counts(questions: 20, allTopics: false, hasLeaderboard: true))
    XCTAssertFalse(QuizRanking.counts(questions: 20, allTopics: true, hasLeaderboard: false))
  }

  func testLeaderboardIDsFollowAppleRules() {
    XCTAssertTrue(QuizRanking.isValidLeaderboardID("quiz.pubquiz_edition_01"))
    XCTAssertFalse(QuizRanking.isValidLeaderboardID(""))
    XCTAssertFalse(QuizRanking.isValidLeaderboardID("quiz/pubquiz"))
    XCTAssertFalse(QuizRanking.isValidLeaderboardID("quiz pubquiz"))
    XCTAssertFalse(QuizRanking.isValidLeaderboardID(String(repeating: "a", count: 101)))
  }
}

@MainActor
final class ScoreOutboxTests: XCTestCase {
  private var defaults: UserDefaults!
  private let suite = "ScoreOutboxTests"

  override func setUp() {
    super.setUp()
    UserDefaults().removePersistentDomain(forName: suite)
    defaults = UserDefaults(suiteName: suite)
  }

  override func tearDown() {
    UserDefaults().removePersistentDomain(forName: suite)
    super.tearDown()
  }

  func testSuccessfulReportSubmitsAndReturnsRank() async {
    let stub = StubRanking()
    let outbox = ScoreOutbox(service: stub, defaults: defaults)
    let state = await outbox.report(score: 14, leaderboardID: "quiz.a")
    XCTAssertEqual(state, .ready(LeaderboardStanding(rank: 3, total: 10, score: 14)))
    XCTAssertEqual(stub.submitted.map(\.score), [14])
    XCTAssertTrue(outbox.pending.isEmpty)
  }

  func testSignedOutKeepsScoreAndSendsItLater() async {
    let stub = StubRanking()
    stub.isSignedIn = false
    let outbox = ScoreOutbox(service: stub, defaults: defaults)
    let state = await outbox.report(score: 12, leaderboardID: "quiz.a")
    XCTAssertEqual(state, .signedOut)
    XCTAssertEqual(outbox.pending.count, 1)
    XCTAssertTrue(stub.submitted.isEmpty)

    stub.isSignedIn = true
    let sent = await outbox.flush()
    XCTAssertTrue(sent)
    XCTAssertEqual(stub.submitted.map(\.score), [12])
    XCTAssertTrue(outbox.pending.isEmpty)
  }

  func testFailureKeepsScoresAcrossRelaunch() async {
    let stub = StubRanking()
    stub.failSubmit = true
    var outbox: ScoreOutbox? = ScoreOutbox(service: stub, defaults: defaults)
    let state = await outbox?.report(score: 9, leaderboardID: "quiz.a")
    XCTAssertEqual(state, .failed)
    outbox = nil

    stub.failSubmit = false
    let reloaded = ScoreOutbox(service: stub, defaults: defaults)
    XCTAssertEqual(reloaded.pending.map(\.score), [9], "das Ergebnis überlebt einen Neustart")
    let sent = await reloaded.flush()
    XCTAssertTrue(sent)
    XCTAssertEqual(stub.submitted.map(\.score), [9])
  }

  func testOlderScoresGoOutInOrder() async {
    let stub = StubRanking()
    stub.failSubmit = true
    let outbox = ScoreOutbox(service: stub, defaults: defaults)
    _ = await outbox.report(score: 5, leaderboardID: "quiz.a")
    stub.failSubmit = false
    _ = await outbox.report(score: 17, leaderboardID: "quiz.a")
    XCTAssertEqual(stub.submitted.map(\.score), [5, 17])
    XCTAssertTrue(outbox.pending.isEmpty)
  }
}

@MainActor
final class RankedQuizTests: XCTestCase {
  private var models: [AppModel] = []

  private var suites: [String] = []
  private var savedLeaderboards: Any?  // wie in AppStorageModeTests: Einstellungen der App zurücklegen

  override func setUp() {
    super.setUp()
    savedLeaderboards = UserDefaults.standard.object(forKey: "leaderboards.v1")
    UserDefaults.standard.removeObject(forKey: "leaderboards.v1")
  }

  override func tearDown() {
    for suite in suites { UserDefaults().removePersistentDomain(forName: suite) }
    suites = []
    if let savedLeaderboards {
      UserDefaults.standard.set(savedLeaderboards, forKey: "leaderboards.v1")
    } else {
      UserDefaults.standard.removeObject(forKey: "leaderboards.v1")
    }
    super.tearDown()
  }

  private func model(_ stub: StubRanking) -> AppModel {
    // Eigener Speicher für offene Ergebnisse: die Tests dürfen die der App nicht lesen oder löschen.
    let suite = "RankedQuizTests-\(UUID().uuidString)"
    suites.append(suite)
    let model = AppModel(
      quizHistory: QuizHistoryStore(url: nil), ranking: stub, outboxDefaults: UserDefaults(suiteName: suite))
    models.append(model)
    return model
  }

  private func waitForRank(_ quiz: QuizSession) async {
    for _ in 0..<50 where quiz.rankState == .loading || quiz.rankState == .none {
      try? await Task.sleep(for: .milliseconds(20))
    }
  }

  func testRankedRoundReportsItsScore() async {
    let stub = StubRanking()
    let app = model(stub)
    let cards = (0..<25).map { makeCard($0) }
    let quiz = QuizSession(
      deckID: "Quiz", deckName: "Quiz", cards: cards, length: .count(20), model: app,
      leaderboardID: "quiz.a")
    while !quiz.isFinished { quiz.answer(correct: quiz.answered < 14) }
    XCTAssertEqual(quiz.result?.ranked, true)
    await waitForRank(quiz)
    XCTAssertEqual(stub.submitted.map(\.score), [14])
    XCTAssertEqual(quiz.rankState, .ready(LeaderboardStanding(rank: 3, total: 10, score: 14)))
  }

  func testRoundWithoutLeaderboardOrWrongLengthIsNotReported() async {
    let stub = StubRanking()
    let app = model(stub)
    let cards = (0..<25).map { makeCard($0) }
    let plain = QuizSession(deckID: "Quiz", deckName: "Quiz", cards: cards, length: .count(20), model: app)
    while !plain.isFinished { plain.answer(correct: true) }
    let short = QuizSession(
      deckID: "Quiz", deckName: "Quiz", cards: cards, length: .count(10), model: app,
      leaderboardID: "quiz.a")
    while !short.isFinished { short.answer(correct: true) }
    try? await Task.sleep(for: .milliseconds(100))
    XCTAssertTrue(stub.submitted.isEmpty)
    XCTAssertEqual(plain.rankState, .none)
    XCTAssertEqual(short.rankState, .none)
  }

  func testRestartForgetsTheOldRank() async {
    let app = model(StubRanking())
    let quiz = QuizSession(
      deckID: "Quiz", deckName: "Quiz", cards: (0..<20).map { makeCard($0) }, length: .all,
      model: app, leaderboardID: "quiz.a")
    while !quiz.isFinished { quiz.answer(correct: true) }
    await waitForRank(quiz)
    quiz.restart()
    XCTAssertEqual(quiz.rankState, .none)
  }

  func testCatalogTeachesLeaderboardsByFolderName() throws {
    let app = model(StubRanking())
    func catalog(_ leaderboard: String?) throws -> DiscoverCatalog {
      let field = leaderboard.map { ", \"leaderboard\": \"\($0)\"" } ?? ""
      let json = """
        {"version": 1, "decks": [{"id": "pubquiz-edition-01", "title": "P", "subtitle": "", "description": "",
        "language": "de", "tags": [], "cardCount": 1, "folderName": "Pubquiz - Edition 1", "revision": 1,
        "size": 1, "files": ["a.md"]\(field)}]}
        """
      return try DiscoverConfig.decode(Data(json.utf8))
    }
    app.learnLeaderboards(from: try catalog("quiz.pubquiz_edition_01"))
    XCTAssertEqual(app.leaderboardID(forDeckID: "Pubquiz - Edition 1"), "quiz.pubquiz_edition_01")
    XCTAssertNil(app.leaderboardID(forDeckID: "Eigenes Deck"))

    app.learnLeaderboards(from: try catalog("quiz/ungültig"))
    XCTAssertNil(app.leaderboardID(forDeckID: "Pubquiz - Edition 1"), "ungültige Kennung wird ignoriert")

    app.learnLeaderboards(from: try catalog("quiz.pubquiz_edition_01"))
    app.learnLeaderboards(from: DiscoverCatalog(version: 1, decks: []))
    XCTAssertEqual(
      app.leaderboardID(forDeckID: "Pubquiz - Edition 1"), "quiz.pubquiz_edition_01",
      "ein leerer Katalog löscht nichts")
  }
}
