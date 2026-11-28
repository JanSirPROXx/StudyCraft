import Foundation

// Die Rangliste, reine Rechnung ohne Game Center selbst (das liegt in Model/GameCenter.swift).
//
// Nur Runden, die für alle gleich sind, dürfen zählen: genau 20 Fragen aus dem ganzen Deck (alle Themen an).
// Der Punktestand ist die Zahl der richtigen Antworten.
enum QuizRanking {
  static var length: Int {
    #if DEBUG
      // Zum Ausprobieren: `-StudyCraftRankedLength 3` macht aus der Rangliste eine Runde mit drei Fragen.
      let arguments = CommandLine.arguments
      if let flag = arguments.firstIndex(of: "-StudyCraftRankedLength"), flag + 1 < arguments.count,
        let value = Int(arguments[flag + 1]), value > 0
      {
        return value
      }
    #endif
    return 20
  }

  static func counts(questions: Int, allTopics: Bool, hasLeaderboard: Bool) -> Bool {
    hasLeaderboard && allTopics && questions == length
  }

  // Für Ranglisten-Kennungen: nur Buchstaben, Ziffern, Punkt und Unterstrich, wie Apple es erlaubt.
  static func isValidLeaderboardID(_ id: String) -> Bool {
    !id.isEmpty && id.count <= 100
      && id.allSatisfy { $0.isASCII && ($0.isLetter || $0.isNumber || $0 == "." || $0 == "_") }
  }
}

// Wo man mit seinem besten Ergebnis in der Rangliste steht.
struct LeaderboardStanding: Equatable, Sendable {
  var rank: Int
  var total: Int
  var score: Int
  var isRecurring = false  // wöchentlich zurückgesetzt
  var resetsAt: Date?

  // Wie viel Prozent der Spieler man hinter sich gelassen hat; bei einem einzigen Spieler gibt es keinen Vergleich.
  var beatPercent: Int? {
    guard total > 1, rank >= 1, rank <= total else { return nil }
    return Int((Double(total - rank) / Double(total) * 100).rounded(.down))
  }
}

// Was die Ergebnisansicht zum Rang zeigt.
enum RankState: Equatable, Sendable {
  case none  // die Runde zählt nicht für eine Rangliste
  case loading
  case ready(LeaderboardStanding)
  case signedOut  // nicht bei Game Center angemeldet; das Ergebnis wird später gesendet
  case failed  // kein Netz oder ein Fehler; das Ergebnis wird später gesendet
}
