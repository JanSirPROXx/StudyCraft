import GameKit
import Observation
import UIKit

// Game Center ist die ganze Rangliste: Apple speichert die Punkte und rechnet den Rang aus, es gibt keinen
// eigenen Server. Die App meldet nur ein Ergebnis und fragt den Rang ab.

@MainActor
protocol RankingService: AnyObject {
  var isSignedIn: Bool { get }
  // Meldet den Spieler an (falls nötig mit dem Anmeldebildschirm) und kehrt zurück, wenn das entschieden ist.
  func authenticate() async
  func submit(score: Int, to leaderboardID: String) async throws
  func standing(for leaderboardID: String) async throws -> LeaderboardStanding?
  func showLeaderboard(_ leaderboardID: String)
}

// MARK: Echtes Game Center

@MainActor @Observable
final class GameCenterService: RankingService {
  private(set) var isSignedIn = false
  @ObservationIgnored private var started = false
  @ObservationIgnored private var presenting = false  // der Anmeldebildschirm von Apple ist offen
  @ObservationIgnored private var waiters: [CheckedContinuation<Void, Never>] = []
  @ObservationIgnored private var giveUp: Task<Void, Never>?
  @ObservationIgnored private let dismisser = Dismisser()

  // Wie lange Game Center Zeit hat, sich zu melden, bevor der Spieler als nicht angemeldet gilt. Zeigt Apple den
  // Anmeldebildschirm, bekommt der Spieler deutlich länger.
  static let answerTimeout: Duration = .seconds(8)
  static let signInTimeout: Duration = .seconds(120)

  func authenticate() async {
    if GKLocalPlayer.local.isAuthenticated {
      isSignedIn = true
      return
    }
    await withCheckedContinuation { (continuation: CheckedContinuation<Void, Never>) in
      waiters.append(continuation)
      scheduleGiveUp(presenting ? Self.signInTimeout : Self.answerTimeout)
      guard !started else { return }
      started = true
      GKLocalPlayer.local.authenticateHandler = { [weak self] controller, _ in
        Task { @MainActor in
          guard let self else { return }
          if let controller {
            // Der Anmeldebildschirm; die Antwort kommt erst, wenn er wieder zu ist.
            self.presenting = true
            self.scheduleGiveUp(Self.signInTimeout)
            UIApplication.shared.topViewController?.present(controller, animated: true)
            return
          }
          self.presenting = false
          self.isSignedIn = GKLocalPlayer.local.isAuthenticated
          self.resumeWaiters()
        }
      }
    }
  }

  // Wer nicht antwortet, soll die App nicht ewig warten lassen.
  private func scheduleGiveUp(_ timeout: Duration) {
    giveUp?.cancel()
    giveUp = Task { @MainActor [weak self] in
      try? await Task.sleep(for: timeout)
      guard !Task.isCancelled else { return }
      self?.resumeWaiters()
    }
  }

  private func resumeWaiters() {
    giveUp?.cancel()
    let pending = waiters
    waiters = []
    for waiter in pending { waiter.resume() }
  }

  func submit(score: Int, to leaderboardID: String) async throws {
    try await GKLeaderboard.submitScore(
      score, context: 0, player: GKLocalPlayer.local, leaderboardIDs: [leaderboardID])
  }

  func standing(for leaderboardID: String) async throws -> LeaderboardStanding? {
    guard let board = try await GKLeaderboard.loadLeaderboards(IDs: [leaderboardID]).first else {
      return nil
    }
    let (local, _, total) = try await board.loadEntries(
      for: .global, timeScope: .allTime, range: NSRange(location: 1, length: 1))
    guard let local else { return nil }
    return LeaderboardStanding(
      rank: local.rank, total: total, score: local.score, isRecurring: board.type == .recurring,
      resetsAt: board.nextStartDate)
  }

  func showLeaderboard(_ leaderboardID: String) {
    guard GKLocalPlayer.local.isAuthenticated else { return }
    let controller = GKGameCenterViewController(
      leaderboardID: leaderboardID, playerScope: .global, timeScope: .allTime)
    controller.gameCenterDelegate = dismisser
    UIApplication.shared.topViewController?.present(controller, animated: true)
  }

  private final class Dismisser: NSObject, GKGameCenterControllerDelegate {
    func gameCenterViewControllerDidFinish(_ controller: GKGameCenterViewController) {
      controller.dismiss(animated: true)
    }
  }
}

extension UIApplication {
  var topViewController: UIViewController? {
    let scenes = connectedScenes.compactMap { $0 as? UIWindowScene }
    let scene = scenes.first { $0.activationState == .foregroundActive } ?? scenes.first
    var top = scene?.keyWindow?.rootViewController
    while let presented = top?.presentedViewController { top = presented }
    return top
  }
}

// MARK: Ergebnisse, die noch nicht gesendet sind

struct PendingScore: Codable, Equatable, Sendable {
  var id = UUID()
  var leaderboardID: String
  var score: Int
  var date: Date
}

// Am Tisch gibt es oft kein Netz: ein Ergebnis wird erst gemerkt und dann gesendet, bis es geklappt hat.
@MainActor
final class ScoreOutbox {
  private let service: RankingService
  private let defaults: UserDefaults
  private let key: String
  private(set) var pending: [PendingScore]
  private var flushing = false

  init(
    service: RankingService, defaults: UserDefaults = .standard, key: String = "pendingScores.v1"
  ) {
    self.service = service
    self.defaults = defaults
    self.key = key
    pending =
      defaults.data(forKey: key).flatMap { try? JSONDecoder().decode([PendingScore].self, from: $0) } ?? []
  }

  private func save() {
    if let data = try? JSONEncoder().encode(pending) { defaults.set(data, forKey: key) }
  }

  // Merkt sich das Ergebnis, sendet alles Offene und fragt dann den Rang ab.
  func report(score: Int, leaderboardID: String) async -> RankState {
    pending.append(PendingScore(leaderboardID: leaderboardID, score: score, date: Date()))
    save()
    await service.authenticate()
    guard service.isSignedIn else { return .signedOut }
    guard await flush() else { return .failed }
    do {
      if let standing = try await service.standing(for: leaderboardID) { return .ready(standing) }
      return .failed
    } catch {
      return .failed
    }
  }

  // Sendet, was offen ist. false: es hat nicht geklappt, die Ergebnisse bleiben für später.
  @discardableResult
  func flush() async -> Bool {
    while flushing { try? await Task.sleep(for: .milliseconds(100)) }
    flushing = true
    defer { flushing = false }
    while let next = pending.first {
      do {
        try await service.submit(score: next.score, to: next.leaderboardID)
        pending.removeFirst()
        save()
      } catch {
        return false
      }
    }
    return true
  }
}

// MARK: Nur für die Entwicklung

#if DEBUG
  // Mit `-StudyCraftFakeRank 42/380` oder `-StudyCraftFakeRank signedout` lässt sich die Oberfläche ohne
  // Game Center ansehen (das braucht einen Eintrag in App Store Connect).
  @MainActor
  final class FakeRankingService: RankingService {
    let isSignedIn: Bool
    private let result: LeaderboardStanding?

    init?(arguments: [String] = CommandLine.arguments) {
      guard let flag = arguments.firstIndex(of: "-StudyCraftFakeRank"), flag + 1 < arguments.count else {
        return nil
      }
      let value = arguments[flag + 1]
      if value == "signedout" {
        isSignedIn = false
        result = nil
      } else {
        let parts = value.split(separator: "/").compactMap { Int($0) }
        guard parts.count == 2 else { return nil }
        isSignedIn = true
        result = LeaderboardStanding(rank: parts[0], total: parts[1], score: 0)
      }
    }

    func authenticate() async {}
    func submit(score: Int, to leaderboardID: String) async throws {}
    func standing(for leaderboardID: String) async throws -> LeaderboardStanding? {
      try? await Task.sleep(for: .milliseconds(700))
      return result
    }
    func showLeaderboard(_ leaderboardID: String) {}
  }
#endif
