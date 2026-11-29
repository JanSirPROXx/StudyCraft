import SwiftUI

// Die Quizansicht: oben der Fortschritt und die Punkte, in der Mitte die Frage (Tippen deckt die Antwort auf),
// danach geht es mit einem Wisch nach rechts („richtig“) oder links („falsch“) weiter. Am Ende steht das Ergebnis.
struct QuizView: View {
  let session: QuizSession
  let close: () -> Void
  @Environment(AppModel.self) private var app
  @State private var burst = 0
  @State private var confirmQuit = false
  @State private var reward: RewardController?  // nur im Ultra-Dopamin-Modus

  var body: some View {
    ZStack {
      Theme.background.ignoresSafeArea()
      VStack(spacing: 0) {
        if let card = session.current {
          header
          cardArea(card)
          controls
        } else if let result = session.result {
          QuizResultView(session: session, result: result, close: close)
        }
      }
      .frame(maxWidth: 820)
    }
    .onAppear {
      if app.ultraDopamine, reward == nil { reward = RewardController(sound: app.ultraSound) }
    }
    .confirmationDialog("Quiz abbrechen?", isPresented: $confirmQuit, titleVisibility: .visible) {
      Button("Quiz abbrechen", role: .destructive, action: close)
      Button("Weiterspielen", role: .cancel) {}
    } message: {
      Text("Das bisherige Ergebnis geht verloren.")
    }
  }

  // MARK: Kopf

  private func roundButton(_ symbol: String, label: String, action: @escaping () -> Void)
    -> some View
  {
    Button(action: action) {
      Image(systemName: symbol)
        .font(.system(size: 15, weight: .semibold))
        .foregroundStyle(Theme.textSecondary)
        .frame(width: 36, height: 36)
        .background(Theme.field, in: Circle())
    }
    .accessibilityLabel(label)
  }

  private var header: some View {
    HStack(spacing: 12) {
      roundButton("xmark", label: "Quiz beenden") {
        if session.answered == 0 { close() } else { confirmQuit = true }
      }
      .keyboardShortcut(.escape, modifiers: [])

      roundButton("arrow.uturn.backward", label: "Letzte Antwort zurücknehmen") {
        Haptics.selection()
        withAnimation(.spring(response: 0.45, dampingFraction: 0.85)) { session.undo() }
      }
      .keyboardShortcut("z", modifiers: .command)
      .disabled(!session.canUndo)
      .opacity(session.canUndo ? 1 : 0.35)

      QuizProgressBar(fraction: session.fraction)
        .frame(height: 6)
        .accessibilityLabel("Fortschritt")
        .accessibilityValue("Frage \(session.position) von \(session.total)")

      Text("\(session.position)/\(session.total)")
        .font(.footnote.monospacedDigit())
        .foregroundStyle(Theme.textSecondary)

      scoreChip
    }
    .padding(.horizontal, 16)
    .padding(.vertical, 10)
  }

  private var scoreChip: some View {
    HStack(spacing: 4) {
      Image(systemName: session.streak >= 3 ? "flame.fill" : "checkmark")
        .font(.system(size: 11, weight: .bold))
      Text("\(session.correct)")
        .font(.subheadline.weight(.bold).monospacedDigit())
        .contentTransition(.numericText())
    }
    .foregroundStyle(session.streak >= 3 ? Theme.warning : Theme.success)
    .padding(.horizontal, 10)
    .frame(height: 32)
    .background(
      (session.streak >= 3 ? Theme.warning : Theme.success).opacity(0.15), in: Capsule()
    )
    .animation(.snappy, value: session.correct)
    .accessibilityElement(children: .ignore)
    .accessibilityLabel("\(session.correct) richtig")
    .accessibilityValue(session.streak >= 3 ? "\(session.streak) in Folge" : "")
  }

  // MARK: Karte

  private func cardArea(_ card: Card) -> some View {
    QuizCardStage(
      session: session, resolver: session.imageResolver(for: card),
      front: session.currentBlocks.front, back: session.currentBlocks.back,
      reward: reward, celebrate: { burst += 1 }
    )
    .id(session.cardSerial)
    .transition(.scale(scale: 0.93).combined(with: .opacity))
    .padding(.horizontal, 16)
    .padding(.bottom, 12)
    .frame(maxHeight: .infinity)
    .overlay { SparkBurst(trigger: burst).allowsHitTesting(false) }
    .overlay { if let reward { RewardLayer(controller: reward) } }
  }

  // MARK: Bedienung

  @ViewBuilder
  private var controls: some View {
    Group {
      if session.revealed {
        HStack(spacing: 12) {
          answerButton(correct: false)
          answerButton(correct: true)
        }
      } else {
        Button("Antwort zeigen") {
          Haptics.flip()
          session.flip()
        }
        .buttonStyle(PrimaryButtonStyle())
        .keyboardShortcut(.space, modifiers: [])
        .accessibilityIdentifier("revealAnswer")
      }
    }
    .frame(height: 64)
    .padding(.horizontal, 16)
    .padding(.bottom, 10)
  }

  private func answerButton(correct: Bool) -> some View {
    let color = correct ? Theme.success : Theme.danger
    return Button {
      session.request(correct: correct)
    } label: {
      HStack(spacing: 8) {
        Image(systemName: correct ? "checkmark" : "xmark").font(.system(size: 17, weight: .bold))
        Text(correct ? "Richtig" : "Falsch").font(.headline)
      }
      .foregroundStyle(color)
      .frame(maxWidth: .infinity, maxHeight: .infinity)
      .background(color.opacity(0.16), in: RoundedRectangle(cornerRadius: 16, style: .continuous))
    }
    .buttonStyle(.plain)
    .keyboardShortcut(correct ? .rightArrow : .leftArrow, modifiers: [])
    .accessibilityIdentifier(correct ? "answerCorrect" : "answerWrong")
  }
}

private struct QuizProgressBar: View {
  let fraction: Double

  var body: some View {
    GeometryReader { geometry in
      ZStack(alignment: .leading) {
        Capsule().fill(Theme.raised)
        Capsule().fill(Theme.accent)
          .frame(width: max(6, geometry.size.width * fraction))
          .opacity(fraction > 0 ? 1 : 0)
      }
    }
    .animation(.easeOut(duration: 0.3), value: fraction)
  }
}

// MARK: Karte mit Wischgesten

// Die Frage samt ihrem Zustand: umgedreht, gerade gezogen, am Hinausfliegen. Gewischt werden darf jederzeit,
// auch ohne die Antwort aufzudecken: wer eine Frage sofort weiß, wischt sie gleich weg.
private struct QuizCardStage: View {
  let session: QuizSession
  let resolver: ImageResolver
  let front: [MDBlock]
  let back: [MDBlock]
  let reward: RewardController?
  let celebrate: () -> Void

  @State private var dwellTask: Task<Void, Never>?
  @State private var strong = false  // der Finger blieb lang genug: die große Belohnung ist ausgelöst
  @State private var flipped = false
  @State private var offset: CGSize
  @State private var armed = false
  @State private var leaving: Bool?
  @State private var tracking = false
  @State private var horizontal = false

  init(
    session: QuizSession, resolver: ImageResolver, front: [MDBlock], back: [MDBlock],
    reward: RewardController?, celebrate: @escaping () -> Void
  ) {
    self.reward = reward
    self.session = session
    self.resolver = resolver
    self.front = front
    self.back = back
    self.celebrate = celebrate
    _offset = State(initialValue: CGSize(width: session.entryOffset, height: 0))
  }

  // Die Richtung, die gerade gezeigt wird: true = richtig.
  private var shown: Bool? {
    if let leaving { return leaving }
    return abs(offset.width) < 14 ? nil : offset.width > 0
  }

  private var pull: Double {
    leaving != nil ? 1 : min(1, Double(abs(offset.width)) / Double(SwipeRule.trigger))
  }

  var body: some View {
    let direction = shown
    let color = direction.map { $0 ? Theme.success : Theme.danger } ?? .clear

    FlipCard(
      angle: flipped ? 180 : 0,
      front: CardFace(label: "Frage", blocks: front, resolver: resolver),
      back: CardFace(label: "Antwort", blocks: back, resolver: resolver)
    )
    .animation(.spring(response: 0.5, dampingFraction: 0.85), value: flipped)
    .overlay {
      RoundedRectangle(cornerRadius: 28, style: .continuous)
        .fill(color.opacity(0.2 * pull))
        .allowsHitTesting(false)
    }
    .overlay {
      if armed {
        if reward != nil, strong {
          GlowBorder()
            .allowsHitTesting(false)
            .transition(.opacity)
        } else {
          RoundedRectangle(cornerRadius: 28, style: .continuous)
            .strokeBorder(color, lineWidth: 3)
            .allowsHitTesting(false)
            .transition(.opacity)
        }
      }
    }
    .animation(.easeOut(duration: 0.15), value: armed)
    .rotationEffect(.degrees(max(-14, min(14, Double(offset.width) / 22))), anchor: .bottom)
    .offset(offset)
    .contentShape(Rectangle())
    .onTapGesture {
      Haptics.flip()
      session.flip()
    }
    .simultaneousGesture(drag)
    // Das Abzeichen bleibt oben in der Mitte, auch wenn die Karte zur Seite wandert.
    .overlay(alignment: .top) {
      ZStack {
        if let direction {
          QuizBadge(correct: direction)
            .id(direction)
            .transition(.scale(scale: 0.7).combined(with: .opacity))
        }
      }
      .padding(.top, 22)
      .opacity(direction == nil ? 0 : max(pull, armed ? 1 : 0))
      .animation(.spring(response: 0.3, dampingFraction: 0.6), value: direction)
      .allowsHitTesting(false)
    }
    .onChange(of: session.flipTick) { flipped.toggle() }
    .onChange(of: session.requestSerial) {
      if let answer = session.requestedAnswer { commit(answer) }
    }
    .onAppear {
      guard offset != .zero else { return }
      withAnimation(.spring(response: 0.5, dampingFraction: 0.82)) { offset = .zero }
    }
    .onDisappear {
      dwellTask?.cancel()
      reward?.cancelCharge()
    }
  }

  // MARK: Geste

  private var drag: some Gesture {
    DragGesture(minimumDistance: 14, coordinateSpace: .global)
      .onChanged { value in
        guard leaving == nil else { return }
        if !tracking {
          tracking = true
          horizontal = abs(value.translation.width) > abs(value.translation.height) * 1.1
          if horizontal { Haptics.prepare() }
        }
        guard horizontal else { return }
        offset = CGSize(
          width: Self.damped(value.translation.width), height: value.translation.height * 0.2)
        // Ab einer gewissen Strecke ist die Antwort „scharf“; ein Stück zurück hebt sie wieder auf.
        let reached = abs(value.translation.width) >= (armed ? SwipeRule.release : SwipeRule.trigger)
        if reached != armed {
          armed = reached
          if reached {
            Haptics.engage()
            if value.translation.width > 0 { startCharge() }
          } else {
            stopCharge()
          }
        }
      }
      .onEnded { value in
        let wasHorizontal = horizontal
        tracking = false
        horizontal = false
        guard wasHorizontal, leaving == nil else { return }
        if let answer = QuizSwipe.answer(
          dx: value.translation.width, predicted: value.predictedEndTranslation.width)
        {
          commit(answer)
        } else {
          reset()
        }
      }
  }

  // Die Karte folgt dem Finger, wird aber weiter außen träger und verlässt den Bildschirm nicht.
  private static func damped(_ dx: CGFloat) -> CGFloat {
    let limit: CGFloat = 90
    let magnitude = abs(dx)
    let shown = magnitude <= limit ? magnitude : limit + (magnitude - limit) * 0.45
    return dx < 0 ? -shown : shown
  }

  // Im Ultra-Dopamin-Modus lädt sich die Glühbirne auf, solange die Karte nach rechts gezogen bleibt, genau wie
  // bei „Einfach“ im Lernen: ein schneller Wisch gibt nur das kleine Häkchen, wer hält, bekommt die große Belohnung.
  private func startCharge() {
    guard let reward else { return }
    reward.beginCharge(duration: SwipeRule.dwell)
    dwellTask?.cancel()
    dwellTask = Task { @MainActor in
      let start = Date()
      while !Task.isCancelled {
        try? await Task.sleep(for: .milliseconds(16))
        if Task.isCancelled { return }
        let progress = min(1, Date().timeIntervalSince(start) / SwipeRule.dwell)
        reward.update(progress)
        if progress >= 1 {
          strong = true
          reward.burst()  // die Glühbirne blitzt auf, noch während der Finger hält
          return
        }
      }
    }
  }

  private func stopCharge() {
    dwellTask?.cancel()
    reward?.cancelCharge()
    strong = false
  }

  private func reset() {
    stopCharge()
    armed = false
    withAnimation(.spring(response: 0.38, dampingFraction: 0.7)) { offset = .zero }
  }

  // Die Karte fliegt in Wischrichtung hinaus, danach kommt die nächste.
  private func commit(_ correct: Bool) {
    guard leaving == nil else { return }
    leaving = correct
    dwellTask?.cancel()
    if let reward {
      // Ultra-Dopamin: richtig = kleines Häkchen mit Sternchen, außer die große Belohnung kam schon beim Halten;
      // falsch gibt das rote Kreuz mit dumpfer Haptik und traurigem Ton.
      if correct {
        if !strong { reward.smallWin() }
      } else {
        reward.fail()
      }
    } else if correct {
      Haptics.release(strong: false)
      celebrate()
    } else {
      Haptics.selection()
    }
    withAnimation(.easeIn(duration: 0.26)) {
      offset = CGSize(width: correct ? 900 : -900, height: offset.height - 30)
    } completion: {
      withAnimation(.spring(response: 0.4, dampingFraction: 0.86)) { session.answer(correct: correct) }
    }
  }
}

private struct QuizBadge: View {
  let correct: Bool

  var body: some View {
    let color = correct ? Theme.success : Theme.danger
    HStack(spacing: 8) {
      Image(systemName: correct ? "checkmark" : "xmark").font(.system(size: 14, weight: .bold))
      Text(correct ? "Richtig" : "Falsch").font(.headline)
    }
    .foregroundStyle(.white)
    .padding(.horizontal, 16)
    .padding(.vertical, 8)
    .background(color, in: Capsule())
    .shadow(color: color.opacity(0.4), radius: 8, y: 2)
  }
}

// MARK: Rang

// Der Rang aus Game Center unter dem Ergebnis: lädt, zeigt „Platz 42 von 380“ oder sagt, warum es keinen gibt.
private struct RankCard: View {
  let session: QuizSession
  @Environment(AppModel.self) private var app

  var body: some View {
    switch session.rankState {
    case .none:
      if session.leaderboardID == nil, app.leaderboardID(forDeckID: session.deckID) != nil {
        note(
          "trophy",
          "Für die Rangliste zählen nur Runden mit \(QuizRanking.length) Fragen und allen Themen.")
      }
    case .loading:
      HStack(spacing: 10) {
        ProgressView()
        Text("Dein Rang wird geladen …").foregroundStyle(Theme.textSecondary)
      }
      .font(.subheadline)
      .frame(maxWidth: 560, minHeight: 64)
      .surface()
    case .ready(let standing):
      ready(standing)
    case .signedOut:
      note(
        "person.crop.circle.badge.exclamationmark",
        "Melde dich in Game Center an (Einstellungen), um deinen Rang zu sehen. Dein Ergebnis wird dann gesendet.")
    case .failed:
      note("wifi.slash", "Der Rang ist gerade nicht erreichbar. Dein Ergebnis wird später gesendet.")
    }
  }

  private func ready(_ standing: LeaderboardStanding) -> some View {
    VStack(spacing: 6) {
      Label(standing.isRecurring ? "Rang diese Woche" : "Dein Rang", systemImage: "trophy.fill")
        .font(.footnote.weight(.semibold))
        .foregroundStyle(Theme.warning)
      Text(standing.rank == 1 ? "Platz 1!" : "Platz \(standing.rank) von \(standing.total)")
        .font(.title.bold().monospacedDigit())
      if let beat = standing.beatPercent {
        Text("Besser als \(beat) % der Spieler")
          .font(.subheadline)
          .foregroundStyle(Theme.textSecondary)
      }
      if let id = session.leaderboardID {
        Button("Rangliste ansehen") { app.ranking.showLeaderboard(id) }
          .font(.subheadline.weight(.semibold))
          .padding(.top, 4)
      }
    }
    .frame(maxWidth: .infinity)
    .padding(16)
    .background(Theme.card, in: RoundedRectangle(cornerRadius: 20, style: .continuous))
    .frame(maxWidth: 560)
    .accessibilityElement(children: .combine)
    .accessibilityIdentifier("rankCard")
  }

  private func note(_ symbol: String, _ text: String) -> some View {
    Label {
      Text(text).font(.footnote)
    } icon: {
      Image(systemName: symbol)
    }
    .foregroundStyle(Theme.textSecondary)
    .padding(14)
    .frame(maxWidth: 560, alignment: .leading)
    .background(Theme.card, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
  }
}

// MARK: Ergebnis

private struct QuizResultView: View {
  let session: QuizSession
  let result: QuizResult
  let close: () -> Void
  @Environment(AppModel.self) private var app
  @State private var shownFraction = 0.0

  private var isRecord: Bool { app.quizHistory.history.isRecord(result) }

  private var tint: Color {
    switch result.fraction {
    case 0.7...: Theme.success
    case 0.4...: Theme.warning
    default: Theme.danger
    }
  }

  private var title: String {
    switch result.fraction {
    case 1: "Fehlerlos!"
    case 0.8...: "Stark!"
    case 0.6...: "Gut gespielt"
    case 0.4...: "Geht noch besser"
    default: "Nächstes Mal klappt’s"
    }
  }

  var body: some View {
    VStack(spacing: 0) {
      ScrollView {
        VStack(spacing: 22) {
          VStack(spacing: 14) {
            ring
            Text(title).font(.largeTitle.bold())
            if isRecord {
              Label("Neuer Rekord", systemImage: "trophy.fill")
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(Theme.warning)
                .padding(.horizontal, 12).padding(.vertical, 6)
                .background(Theme.warning.opacity(0.15), in: Capsule())
            }
            Text(subtitle)
              .font(.body)
              .foregroundStyle(Theme.textSecondary)
              .multilineTextAlignment(.center)
          }
          .padding(.top, 28)
          RankCard(session: session)
          if !session.wrongCards.isEmpty { missed }
        }
        .padding(.horizontal, 20)
      }
      VStack(spacing: 10) {
        Button {
          withAnimation(.snappy) { session.restart() }
        } label: {
          Label("Nochmal spielen", systemImage: "arrow.clockwise")
        }
        .buttonStyle(PrimaryButtonStyle())
        .accessibilityIdentifier("playAgain")
        Button("Fertig", action: close)
          .font(.subheadline.weight(.medium))
          .frame(maxWidth: .infinity, minHeight: 44)
          .keyboardShortcut(.return, modifiers: [])
          .accessibilityIdentifier("quizDone")
      }
      .padding(.horizontal, 24)
      .padding(.vertical, 10)
      .frame(maxWidth: 520)
    }
    .task {
      Haptics.success()
      withAnimation(.easeOut(duration: 1.0).delay(0.15)) { shownFraction = result.fraction }
    }
  }

  private var ring: some View {
    ZStack {
      Circle().stroke(Theme.raised, lineWidth: 16)
      Circle()
        .trim(from: 0, to: shownFraction)
        .stroke(tint, style: StrokeStyle(lineWidth: 16, lineCap: .round))
        .rotationEffect(.degrees(-90))
      VStack(spacing: 0) {
        Text("\(result.correct)")
          .font(.system(size: 64, weight: .bold, design: .rounded).monospacedDigit())
        Text("von \(result.total)")
          .font(.subheadline)
          .foregroundStyle(Theme.textSecondary)
      }
    }
    .frame(width: 190, height: 190)
    .accessibilityElement(children: .ignore)
    .accessibilityLabel("\(result.correct) von \(result.total) richtig")
  }

  private var subtitle: String {
    var parts = ["\(result.percent) % richtig"]
    let minutes = Int((result.seconds / 60).rounded())
    parts.append(minutes >= 1 ? "\(minutes) Min" : "unter 1 Min")
    if session.bestStreak >= 3 { parts.append("\(session.bestStreak) in Folge") }
    return parts.joined(separator: " · ")
  }

  // Was falsch war, mit der Antwort, damit man es mitnimmt.
  private var missed: some View {
    VStack(alignment: .leading, spacing: 12) {
      Text("Das war falsch")
        .font(.footnote.weight(.semibold))
        .foregroundStyle(Theme.textSecondary)
      VStack(spacing: 0) {
        let cards = session.wrongCards
        ForEach(Array(cards.enumerated()), id: \.element.id) { index, card in
          VStack(alignment: .leading, spacing: 4) {
            Text(Self.plain(card.front))
              .font(.subheadline)
              .foregroundStyle(Theme.textSecondary)
              .lineLimit(3)
            Text(Self.plain(card.back))
              .font(.subheadline.weight(.semibold))
              .lineLimit(3)
          }
          .frame(maxWidth: .infinity, alignment: .leading)
          .padding(14)
          if index < cards.count - 1 { Divider().overlay(Theme.separator).padding(.leading, 14) }
        }
      }
      .background(Theme.card, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
    }
    .frame(maxWidth: 560)
    .padding(.bottom, 12)
  }

  private static func plain(_ markdown: String) -> AttributedString {
    let options = AttributedString.MarkdownParsingOptions(
      interpretedSyntax: .inlineOnlyPreservingWhitespace)
    return (try? AttributedString(markdown: markdown, options: options)) ?? AttributedString(markdown)
  }
}
