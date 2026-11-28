import SwiftUI

@main
struct StudyCraftApp: App {
  @State private var model = AppModel()

  var body: some Scene {
    WindowGroup {
      RootView()
        .environment(model)
        .preferredColorScheme(model.appearance.colorScheme)
        .tint(Theme.accent)
    }
  }
}

struct RootView: View {
  @Environment(AppModel.self) private var model
  @Environment(\.scenePhase) private var scenePhase
  @State private var showSplash = true

  var body: some View {
    @Bindable var model = model
    Group {
      if model.isRestoring {
        Theme.background.ignoresSafeArea()
          .overlay { ProgressView() }
      } else if model.rootURL == nil {
        WelcomeView()
      } else {
        TabView(selection: $model.selectedTab) {
          DeckListView()
            .tabItem { Label("Decks", systemImage: "rectangle.stack") }
            .tag(RootTab.decks)
          DiscoverView()
            .tabItem { Label("Entdecken", systemImage: "sparkles.rectangle.stack") }
            .tag(RootTab.discover)
          StatsView()
            .tabItem { Label("Statistik", systemImage: "chart.bar.xaxis") }
            .tag(RootTab.stats)
        }
        .sheet(item: $model.quizSetup) { node in
          QuizSetupView(node: node)
            .environment(model)
        }
        .fullScreenCover(item: $model.activeQuiz) { quiz in
          QuizView(session: quiz) { model.activeQuiz = nil }
            .environment(model)
        }
      }
    }
    .overlay {
      // Der Ladebildschirm deckt den Start ab und blendet aus, sobald der Lernordner offen ist.
      if showSplash {
        SplashView()
          .transition(.opacity.combined(with: .scale(scale: 1.06)))
          .zIndex(1)
      }
    }
    .task {
      let started = Date()
      await model.restore()
      let remaining = SplashTiming.minimum - Date().timeIntervalSince(started)
      if remaining > 0 { try? await Task.sleep(for: .seconds(remaining)) }
      withAnimation(.easeInOut(duration: 0.45)) { showSplash = false }
      await model.refreshLeaderboards()
      if !model.scoreOutbox.pending.isEmpty {
        await model.ranking.authenticate()
        await model.scoreOutbox.flush()
      }
    }
    .onChange(of: scenePhase) { _, phase in model.setActive(phase == .active) }
    .fullScreenCover(item: $model.activeSession) { session in
      StudyView(session: session) { model.activeSession = nil }
        .environment(model)
    }
    .alert(
      "StudyCraft",
      isPresented: Binding(
        get: { model.errorMessage != nil }, set: { if !$0 { model.errorMessage = nil } })
    ) {
      Button("OK") { model.errorMessage = nil }
    } message: {
      Text(model.errorMessage ?? "")
    }
  }
}

struct WelcomeView: View {
  @Environment(AppModel.self) private var model
  @State private var picking = false

  var body: some View {
    VStack(spacing: 22) {
      Spacer()
      Image(systemName: "rectangle.stack.fill")
        .font(.system(size: 64, weight: .light))
        .foregroundStyle(Theme.newBlue)
      VStack(spacing: 10) {
        Text("StudyCraft")
          .font(.system(size: 36, weight: .bold))
        Text("Quizfragen für den Abend,\nKarten zum Lernen.")
          .font(.title3)
          .foregroundStyle(Theme.textSecondary)
          .multilineTextAlignment(.center)
      }
      Spacer()
      VStack(spacing: 14) {
        Button("Direkt loslegen") {
          model.useAppStorage()
          model.selectedTab = .discover  // ohne Decks gibt es nichts zu spielen
        }
        .buttonStyle(PrimaryButtonStyle())
        .accessibilityIdentifier("startWithoutFolder")
        Button("Lernordner wählen …") { picking = true }
          .buttonStyle(SecondaryButtonStyle())
          .accessibilityIdentifier("chooseFolder")
        Text(
          "Ohne Ordner liegen deine Decks in der App. Einen Ordner in iCloud Drive kannst du jederzeit in den Einstellungen wählen: Dort wird jeder Unterordner zu einem Deck, jede Markdown-Datei mit @studyCraft in der ersten Zeile zu Karten."
        )
        .font(.footnote)
        .foregroundStyle(Theme.textTertiary)
        .multilineTextAlignment(.center)
      }
    }
    .padding(28)
    .frame(maxWidth: 480)
    .frame(maxWidth: .infinity, maxHeight: .infinity)
    .background(Theme.background)
    .foregroundStyle(Theme.textPrimary)
    .fileImporter(isPresented: $picking, allowedContentTypes: [.folder]) { result in
      switch result {
      case .success(let url): model.choose(url)
      case .failure(let error): model.errorMessage = error.localizedDescription
      }
    }
  }
}
