import SwiftUI

struct SettingsView: View {
  @Environment(AppModel.self) private var model
  @Environment(\.dismiss) private var dismiss
  @State private var picking = false
  @State private var change: StorageChange?

  // Ein Wechsel des Speicherorts wartet auf die Antwort, ob die Decks mitkommen.
  private enum StorageChange {
    case folder(URL)
    case app
  }

  var body: some View {
    @Bindable var model = model
    NavigationStack {
      Form {
        Section {
          LabeledContent("Aktueller Speicherort", value: model.rootName)
          Button(model.usesAppStorage ? "Ordner wählen …" : "Ordner wechseln …") { picking = true }
          if !model.usesAppStorage {
            Button("In der App speichern") { change = .app }
          }
        } header: {
          Text("Speicherort")
        } footer: {
          Text(
            model.usesAppStorage
              ? "Deine Decks liegen in der App auf diesem Gerät, ohne Synchronisierung. Wird die App gelöscht, gehen sie verloren. Wähle einen Ordner in iCloud Drive, um sie zu sichern, zu synchronisieren und mit anderen Programmen zu bearbeiten."
              : "Jeder Unterordner wird ein Deck, jede .md-Datei mit @studyCraft in der ersten Zeile liefert Karten. Der Lernfortschritt liegt im Unterordner „_StudyCraft“ und wird mit iCloud synchronisiert."
          )
        }

        Section("Darstellung") {
          Picker("Erscheinungsbild", selection: $model.appearance) {
            ForEach(AppearanceMode.allCases) { mode in Text(mode.title).tag(mode) }
          }
          .pickerStyle(.segmented)
        }

        Section {
          Toggle("Ultra-Dopamin-Modus", isOn: $model.ultraDopamine)
            .accessibilityIdentifier("ultraDopamine")
          if model.ultraDopamine {
            Toggle("Ton", isOn: $model.ultraSound)
            NavigationLink("Ausprobieren") { RewardPreview() }
          }
        } header: {
          Text("Belohnung")
        } footer: {
          Text(
            "Wischen nach rechts wird zum Aha-Moment: Beim Halten lädt sich eine Glühbirne mit Vibration, Ton und Leuchten immer stärker auf und blitzt bei „Einfach“ mit Sternen, Konfetti und einer „in Folge“-Serie auf. Der Ton folgt dem Stumm-Schalter."
          )
        }

        Section("Hilfe") {
          NavigationLink("Kartenformat") { FormatHelpView() }
        }

        Section("Info") {
          Link("Datenschutzerklärung", destination: AppLinks.privacy)
          Link("Support und Feedback", destination: AppLinks.support)
          NavigationLink("Quellen und Lizenzen") { CreditsView() }
          LabeledContent("Version", value: AppLinks.version)
        }
      }
      .navigationTitle("Einstellungen")
      .navigationBarTitleDisplayMode(.inline)
      .toolbar {
        ToolbarItem(placement: .confirmationAction) { Button("Fertig") { dismiss() } }
      }
      .scrollContentBackground(.hidden)
      .background(Theme.background)
      .fileImporter(isPresented: $picking, allowedContentTypes: [.folder]) { result in
        switch result {
        case .success(let url):
          // Aus der App heraus fragt Einstellungen erst, ob die Decks mit umziehen.
          if model.usesAppStorage {
            change = .folder(url)
          } else {
            model.choose(url)
            dismiss()
          }
        case .failure(let error):
          model.errorMessage = error.localizedDescription
        }
      }
      .confirmationDialog(
        change.map { if case .app = $0 { "In der App speichern?" } else { "In den neuen Ordner wechseln?" } } ?? "",
        isPresented: Binding(get: { change != nil }, set: { if !$0 { change = nil } }),
        titleVisibility: .visible
      ) {
        Button("Decks mitnehmen") { apply(copy: true) }
        Button("Ohne Decks wechseln") { apply(copy: false) }
        Button("Abbrechen", role: .cancel) {}
      } message: {
        Text("Die Decks werden kopiert, nichts wird überschrieben. Am alten Ort bleiben sie liegen.")
      }
    }
  }

  private func apply(copy: Bool) {
    switch change {
    case .folder(let url): model.choose(url, copyFromApp: copy)
    case .app: model.useAppStorage(copyFromFolder: copy)
    case nil: return
    }
    change = nil
    dismiss()
  }
}

struct FormatHelpView: View {
  private let example = FormatExample.text

  var body: some View {
    ScrollView {
      VStack(alignment: .leading, spacing: 16) {
        Text(
          "Eine Markdown-Datei wird zur Karte, wenn ihre erste Zeile eine Kennung enthält:"
        )
        VStack(alignment: .leading, spacing: 6) {
          Text("`@studyCraft` – die Datei ist eine einzelne Karte")
          Text("`@studyCraft_List` – die Datei enthält mehrere Karten")
        }
        .font(.subheadline)

        Text(example)
          .font(.system(.footnote, design: .monospaced))
          .padding(14)
          .frame(maxWidth: .infinity, alignment: .leading)
          .background(Theme.field, in: RoundedRectangle(cornerRadius: 12, style: .continuous))
          .textSelection(.enabled)

        Button {
          UIPasteboard.general.string = example
        } label: {
          Label("Beispiel kopieren", systemImage: "doc.on.doc")
        }

        VStack(alignment: .leading, spacing: 8) {
          Text("**---** trennt Vorder- und Rückseite.")
          Text("**===** trennt mehrere Karten in einer Datei.")
          Text("`<!-- hidden -->` als eigene Zeile in einer Karte blendet sie aus.")
          Text(
            "Unterstützt werden Überschriften, **fett**, *kursiv*, Listen, Code-Blöcke, Tabellen und Bilder – `![Text](bild.png)` oder `![[bild.png]]` aus demselben Ordner."
          )
        }
        .font(.subheadline)
        .foregroundStyle(Theme.textSecondary)
      }
      .padding(20)
    }
    .navigationTitle("Kartenformat")
    .navigationBarTitleDisplayMode(.inline)
    .background(Theme.background)
  }
}

enum AppLinks {
  static let privacy = URL(string: "https://jansirproxx.github.io/StudyCraft/datenschutz")!
  static let support = URL(string: "https://jansirproxx.github.io/StudyCraft/")!

  static var version: String {
    let info = Bundle.main.infoDictionary
    let short = info?["CFBundleShortVersionString"] as? String ?? "1.0"
    let build = info?["CFBundleVersion"] as? String ?? "1"
    return "\(short) (\(build))"
  }
}

struct CreditsView: View {
  var body: some View {
    ScrollView {
      VStack(alignment: .leading, spacing: 18) {
        block(
          "Entdecken-Decks",
          "Die Decks in „Entdecken“ wurden für StudyCraft zusammengestellt. Sie werden beim Laden als normale Markdown-Dateien in deinen Lernordner kopiert, du kannst sie frei bearbeiten."
        )
        block(
          "Landkarten",
          "Die Länder- und Kantonskarten sind aus Natural Earth gezeichnet (gemeinfrei, naturalearthdata.com). Die Seen der Schweiz-Karten stammen von OpenStreetMap (© OpenStreetMap-Mitwirkende, ODbL). Flaggenbilder: flagcdn.com."
        )
        block(
          "Kantonswappen und Porträts",
          "Wappen und Fotos stammen von Wikimedia Commons (gemeinfrei oder unter Creative-Commons-Lizenzen). Urheber und Lizenz stehen im Deck-Ordner in der Datei „Credits.md“ beziehungsweise „Bildnachweise.md“ und, wo es die Lizenz verlangt, auf der Karte selbst."
        )
        block(
          "Eigene Inhalte",
          "Fragen, Antworten und Texte der Decks wurden für StudyCraft verfasst."
        )
      }
      .padding(20)
      .frame(maxWidth: 640, alignment: .leading)
      .frame(maxWidth: .infinity)
    }
    .background(Theme.background)
    .navigationTitle("Quellen und Lizenzen")
    .navigationBarTitleDisplayMode(.inline)
  }

  private func block(_ title: String, _ text: String) -> some View {
    VStack(alignment: .leading, spacing: 6) {
      Text(title).font(.headline)
      Text(text).font(.subheadline).foregroundStyle(Theme.textSecondary)
    }
  }
}
