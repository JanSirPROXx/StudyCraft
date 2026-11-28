import SwiftUI

// Der leere Decks-Bildschirm, zum Beispiel direkt nach dem ersten Start: statt einer nüchternen Meldung ein
// freundlicher Einstieg, dessen wichtigster Schritt „Quizze entdecken“ ist.
struct EmptyDecksView: View {
  let location: String?  // Name des Lernordners; nil, wenn die Decks in der App liegen
  let discover: () -> Void
  let newDeck: () -> Void
  let format: () -> Void

  var body: some View {
    VStack(spacing: 0) {
      CardStackArt()
        .padding(.bottom, 26)

      VStack(spacing: 10) {
        Text("Zeit für dein erstes Quiz")
          .font(.title.bold())
          .multilineTextAlignment(.center)
        Text(subtitle)
          .font(.body)
          .foregroundStyle(Theme.textSecondary)
          .multilineTextAlignment(.center)
          .fixedSize(horizontal: false, vertical: true)
      }
      .padding(.bottom, 30)

      VStack(spacing: 12) {
        Button(action: discover) {
          Label("Quizze entdecken", systemImage: "sparkles")
        }
        .buttonStyle(PrimaryButtonStyle())
        .accessibilityIdentifier("emptyDiscover")

        Button(action: newDeck) {
          Label("Eigenes Deck anlegen", systemImage: "plus")
        }
        .buttonStyle(SecondaryButtonStyle())
        .accessibilityIdentifier("emptyNewDeck")
      }

      VStack(spacing: 4) {
        Text("Eigene Karten sind Markdown-Dateien mit @studyCraft in der ersten Zeile.")
          .font(.footnote)
          .foregroundStyle(Theme.textTertiary)
          .multilineTextAlignment(.center)
          .fixedSize(horizontal: false, vertical: true)
        Button("Kartenformat ansehen", action: format)
          .font(.footnote.weight(.medium))
      }
      .padding(.top, 22)
    }
    .padding(.horizontal, 28)
    .padding(.top, 8)
    .padding(.bottom, 24)
    .frame(maxWidth: 480)
    .frame(maxWidth: .infinity)
  }

  private var subtitle: String {
    if let location {
      return "In „\(location)“ liegen noch keine Karten. Lade fertige Quizze oder lege ein eigenes Deck an."
    }
    return "Lade fertige Quizze wie Pubquiz, Flaggen oder Hauptstädte – oder lege ein eigenes Deck an."
  }
}

// Ein kleiner Stapel bunter Karten mit einem Fragezeichen vorn, der leicht schwebt.
private struct CardStackArt: View {
  @Environment(\.accessibilityReduceMotion) private var reduceMotion
  @State private var floating = false

  var body: some View {
    ZStack {
      card(color: Theme.warning, angle: -13, offset: CGSize(width: -44, height: 10))
      card(color: Theme.success, angle: 10, offset: CGSize(width: 42, height: 6))
      card(color: Theme.accent, angle: -2, offset: .zero)
        .overlay {
          Text("?")
            .font(.system(size: 84, weight: .heavy, design: .rounded))
            .foregroundStyle(.white)
            .shadow(color: .black.opacity(0.15), radius: 4, y: 2)
        }
      Image(systemName: "sparkle")
        .font(.system(size: 22, weight: .bold))
        .foregroundStyle(Theme.warning)
        .offset(x: 82, y: -78)
      Image(systemName: "sparkle")
        .font(.system(size: 14, weight: .bold))
        .foregroundStyle(Theme.newBlue)
        .offset(x: -84, y: -64)
    }
    .frame(height: 176)
    .offset(y: floating ? -5 : 5)
    .animation(
      reduceMotion ? nil : .easeInOut(duration: 2.6).repeatForever(autoreverses: true), value: floating
    )
    .onAppear { floating = true }
    .accessibilityHidden(true)
  }

  private func card(color: Color, angle: Double, offset: CGSize) -> some View {
    RoundedRectangle(cornerRadius: 26, style: .continuous)
      .fill(color)
      .overlay {
        // Ein Glanz oben links; die Karte selbst bleibt deckend, damit sich die Karten nicht durchscheinen.
        RoundedRectangle(cornerRadius: 26, style: .continuous)
          .fill(
            LinearGradient(
              colors: [.white.opacity(0.28), .clear], startPoint: .topLeading, endPoint: .center)
          )
      }
      .frame(width: 112, height: 150)
      .shadow(color: color.opacity(0.35), radius: 14, y: 8)
      .rotationEffect(.degrees(angle))
      .offset(offset)
  }
}
