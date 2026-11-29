import SwiftUI

// Das Blatt vor einer Quizrunde: wie viele Fragen, und bei Decks mit Unterordnern welche Themen.
struct QuizSetupView: View {
  let node: DeckNode
  @Environment(AppModel.self) private var app
  @Environment(\.horizontalSizeClass) private var sizeClass
  @AppStorage("quizLength") private var storedCount = 20  // 0 = alle Fragen
  @State private var excluded: Set<String> = []

  private struct Topic: Identifiable {
    var id: String
    var name: String
    var cards: [Card]
  }

  // Ein Thema pro Unterordner; Karten direkt im Deck laufen unter „Allgemein“. Ohne Unterordner gibt es
  // nichts zu wählen.
  private var topics: [Topic] {
    guard !node.children.isEmpty else { return [] }
    var result = node.children.map {
      Topic(id: $0.id, name: $0.name, cards: $0.allCards.filter { !$0.hidden })
    }
    let direct = node.cards.filter { !$0.hidden }
    if !direct.isEmpty { result.insert(Topic(id: node.id, name: "Allgemein", cards: direct), at: 0) }
    return result.filter { !$0.cards.isEmpty }
  }

  private var cards: [Card] {
    if topics.isEmpty { return node.allCards.filter { !$0.hidden } }
    return topics.filter { !excluded.contains($0.id) }.flatMap(\.cards)
  }

  private var options: [QuizLength] { QuizLength.options(available: cards.count) }

  private var length: QuizLength {
    if storedCount > 0, storedCount < cards.count { return .count(storedCount) }
    return .all
  }

  private var questionCount: Int { length.resolved(available: cards.count) }

  private var leaderboardID: String? { app.leaderboardID(for: node) }

  // Eine Runde zählt nur, wenn sie für alle gleich ist: 20 Fragen, kein Thema abgewählt.
  private var counts: Bool {
    QuizRanking.counts(
      questions: questionCount, allTopics: excluded.isEmpty, hasLeaderboard: leaderboardID != nil)
  }

  var body: some View {
    ScrollView {
      VStack(alignment: .leading, spacing: 22) {
        header
        lengthPicker
        if leaderboardID != nil { rankingNote }
        if topics.count > 1 { topicList }
      }
      .padding(22)
      .frame(maxWidth: 560)
      .frame(maxWidth: .infinity)
    }
    .safeAreaInset(edge: .bottom) {
      Button {
        app.startQuiz(
          deck: node, cards: cards, length: length, leaderboardID: counts ? leaderboardID : nil)
      } label: {
        Label(
          questionCount == 1 ? "Quiz starten · 1 Frage" : "Quiz starten · \(questionCount) Fragen",
          systemImage: "play.fill")
      }
      .buttonStyle(PrimaryButtonStyle())
      .disabled(cards.isEmpty)
      .opacity(cards.isEmpty ? 0.4 : 1)
      .accessibilityIdentifier("startQuiz")
      .padding(.horizontal, 22)
      .padding(.vertical, 10)
      .frame(maxWidth: 560)
      .frame(maxWidth: .infinity)
      .background(Theme.background)
    }
    .background(Theme.background)
    .task {
      // Die Anmeldung bei Game Center beginnt erst, wenn jemand eine Rangliste vor sich hat.
      if leaderboardID != nil { await app.ranking.authenticate() }
    }
    // Auf dem iPad ist das Blatt ohnehin ein schmales Fenster: dort in voller Höhe, damit die Themen Platz haben.
    .presentationDetents(sizeClass == .regular ? [.large] : [.medium, .large])
    .pageSizedSheet()
    .presentationDragIndicator(.visible)
  }

  private var header: some View {
    VStack(alignment: .leading, spacing: 6) {
      Text("Quiz")
        .font(.footnote.weight(.semibold))
        .textCase(.uppercase)
        .tracking(1.2)
        .foregroundStyle(Theme.accent)
      Text(node.name)
        .font(.largeTitle.bold())
      if let best = app.quizHistory.history.best(deckID: node.id) {
        Label("Rekord: \(best.correct) von \(best.total)", systemImage: "trophy.fill")
          .font(.subheadline)
          .foregroundStyle(Theme.warning)
      } else {
        Text("\(cards.count) Fragen")
          .font(.subheadline)
          .foregroundStyle(Theme.textSecondary)
      }
    }
  }

  private var lengthPicker: some View {
    VStack(alignment: .leading, spacing: 10) {
      Text("Wie viele Fragen?")
        .font(.footnote.weight(.semibold))
        .foregroundStyle(Theme.textSecondary)
      HStack(spacing: 10) {
        ForEach(options) { option in
          let selected = option == length
          Button {
            Haptics.selection()
            if case .count(let n) = option { storedCount = n } else { storedCount = 0 }
          } label: {
            Text(option.title)
              .font(.headline.monospacedDigit())
              .frame(maxWidth: .infinity, minHeight: 48)
              .foregroundStyle(selected ? .white : Theme.textPrimary)
              .background(
                selected ? Theme.accent : Theme.card,
                in: RoundedRectangle(cornerRadius: 14, style: .continuous))
          }
          .buttonStyle(.plain)
          .accessibilityAddTraits(selected ? .isSelected : [])
        }
      }
    }
  }

  private var rankingNote: some View {
    Group {
      if counts {
        Label("Zählt für die Rangliste", systemImage: "trophy.fill")
          .foregroundStyle(Theme.warning)
      } else {
        Label(
          "Für die Rangliste: \(QuizRanking.length) Fragen, alle Themen",
          systemImage: "trophy"
        )
        .foregroundStyle(Theme.textSecondary)
      }
    }
    .font(.subheadline.weight(.medium))
    .accessibilityIdentifier("rankingNote")
  }

  private var topicList: some View {
    VStack(alignment: .leading, spacing: 10) {
      Text("Themen")
        .font(.footnote.weight(.semibold))
        .foregroundStyle(Theme.textSecondary)
      VStack(spacing: 0) {
        ForEach(Array(topics.enumerated()), id: \.element.id) { index, topic in
          let on = !excluded.contains(topic.id)
          Button {
            Haptics.selection()
            // Mindestens ein Thema bleibt an.
            if on, topics.count - excluded.count > 1 {
              excluded.insert(topic.id)
            } else if !on {
              excluded.remove(topic.id)
            }
          } label: {
            HStack {
              Image(systemName: on ? "checkmark.circle.fill" : "circle")
                .foregroundStyle(on ? Theme.accent : Theme.textTertiary)
              Text(topic.name).foregroundStyle(Theme.textPrimary)
              Spacer()
              Text("\(topic.cards.count)")
                .font(.subheadline.monospacedDigit())
                .foregroundStyle(Theme.textTertiary)
            }
            .padding(.horizontal, 14)
            .frame(minHeight: 46)
            .contentShape(Rectangle())
          }
          .buttonStyle(.plain)
          .accessibilityAddTraits(on ? .isSelected : [])
          if index < topics.count - 1 { Divider().overlay(Theme.separator).padding(.leading, 14) }
        }
      }
      .background(Theme.card, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
    }
  }
}

extension View {
  // Ab iOS 18 gibt es für Blätter die Seitengröße; das iPad zeigt sonst nur ein kleines, festes Fenster.
  @ViewBuilder fileprivate func pageSizedSheet() -> some View {
    if #available(iOS 18.0, *) {
      presentationSizing(.page)
    } else {
      self
    }
  }
}
