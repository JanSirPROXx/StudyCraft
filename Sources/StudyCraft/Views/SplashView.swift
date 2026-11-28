import SwiftUI

// Der Ladebildschirm beim Start: das App-Icon baut sich auf. Erst erscheint die blaue Kachel, dann fächern sich
// die orange und die grüne Karte auf, und zuletzt springt das Fragezeichen auf der weißen Karte ein.
// Darunter erscheint der Name mit drei pulsierenden Punkten, solange der Lernordner geöffnet wird.

enum SplashTiming {
  // So lange bleibt der Ladebildschirm mindestens, damit die Animation zu Ende läuft, auch wenn die App
  // schneller bereit wäre.
  static var minimum: TimeInterval {
    #if DEBUG
      if CommandLine.arguments.contains("-StudyCraftSplashStage") { return 60 }
    #endif
    return 1.5
  }
}

struct SplashView: View {
  @Environment(\.accessibilityReduceMotion) private var reduceMotion
  @State private var stage = 0  // 0 leer, 1 Kachel, 2 Karten aufgefächert, 3 Fragezeichen

  var body: some View {
    ZStack {
      Theme.background.ignoresSafeArea()
      VStack(spacing: 30) {
        AppLogoMark(stage: stage)
          .frame(width: 176, height: 176)
        VStack(spacing: 16) {
          Text("StudyCraft")
            .font(.system(size: 34, weight: .bold, design: .rounded))
            .foregroundStyle(Theme.textPrimary)
          LoadingDots()
        }
        .opacity(stage >= 2 ? 1 : 0)
        .offset(y: stage >= 2 ? 0 : 14)
      }
      .offset(y: -24)
    }
    .accessibilityElement(children: .ignore)
    .accessibilityLabel("StudyCraft wird geladen")
    .task { await play() }
  }

  private func play() async {
    #if DEBUG
      let arguments = CommandLine.arguments
      if let flag = arguments.firstIndex(of: "-StudyCraftSplashStage"), flag + 1 < arguments.count,
        let value = Int(arguments[flag + 1])
      {
        stage = value  // zum Ansehen einer einzelnen Stufe
        return
      }
    #endif
    if reduceMotion {
      stage = 3
      return
    }
    withAnimation(.spring(response: 0.55, dampingFraction: 0.72)) { stage = 1 }
    try? await Task.sleep(for: .milliseconds(420))
    withAnimation(.spring(response: 0.62, dampingFraction: 0.6)) { stage = 2 }
    try? await Task.sleep(for: .milliseconds(460))
    withAnimation(.spring(response: 0.45, dampingFraction: 0.5)) { stage = 3 }
  }
}

// Das Icon, gezeichnet in SwiftUI, damit es sich bewegen kann. Maße und Farben folgen dem App-Icon.
struct AppLogoMark: View {
  let stage: Int

  private let orange = [Color(red: 1, green: 0.745, blue: 0.275), Color(red: 0.94, green: 0.51, blue: 0.04)]
  private let green = [Color(red: 0.36, green: 0.84, blue: 0.47), Color(red: 0.11, green: 0.63, blue: 0.27)]
  private let white = [Color.white, Color(red: 0.93, green: 0.957, blue: 0.98)]
  private let questionBlue = Color(red: 0.04, green: 0.46, blue: 0.80)

  var body: some View {
    GeometryReader { geometry in
      let s = min(geometry.size.width, geometry.size.height)
      let fanned = stage >= 2
      ZStack {
        RoundedRectangle(cornerRadius: s * 0.2237, style: .continuous)
          .fill(
            LinearGradient(
              colors: [Color(red: 0.235, green: 0.714, blue: 0.92), Color(red: 0.024, green: 0.478, blue: 0.784)],
              startPoint: .topLeading, endPoint: .bottomTrailing)
          )
          .shadow(color: Color(red: 0.02, green: 0.35, blue: 0.7).opacity(0.35), radius: s * 0.09, y: s * 0.05)

        card(orange, size: s, angle: -16, dx: -0.158, dy: 0.03, open: fanned)
        card(green, size: s, angle: 14, dx: 0.159, dy: 0.016, open: fanned)
        card(white, size: s, angle: -2, dx: 0, dy: -0.007, open: true)
          .overlay {
            Text("?")
              .font(.system(size: s * 0.3125, weight: .heavy, design: .rounded))
              .foregroundStyle(questionBlue)
              .scaleEffect(stage >= 3 ? 1 : 0.2)
              .opacity(stage >= 3 ? 1 : 0)
              .offset(y: -s * 0.005)
          }
      }
      .frame(width: s, height: s)
      .scaleEffect(stage >= 1 ? 1 : 0.55)
      .opacity(stage >= 1 ? 1 : 0)
    }
  }

  // Die Karten liegen zuerst übereinander in der Mitte und fächern sich dann in ihre Lage auf.
  private func card(_ colors: [Color], size s: CGFloat, angle: Double, dx: CGFloat, dy: CGFloat, open: Bool)
    -> some View
  {
    RoundedRectangle(cornerRadius: s * 0.073, style: .continuous)
      .fill(LinearGradient(colors: colors, startPoint: .topLeading, endPoint: .bottomTrailing))
      .frame(width: s * 0.342, height: s * 0.459)
      .shadow(color: .black.opacity(0.18), radius: s * 0.03, y: s * 0.015)
      .rotationEffect(.degrees(open ? angle : 0))
      .offset(x: open ? dx * s : 0, y: open ? dy * s : 0)
      .opacity(open ? 1 : 0)  // vor dem Auffächern liegen sie unsichtbar unter der weißen Karte
  }
}

private struct LoadingDots: View {
  var body: some View {
    TimelineView(.animation) { context in
      let t = context.date.timeIntervalSinceReferenceDate
      HStack(spacing: 9) {
        ForEach(0..<3, id: \.self) { index in
          let wave = (sin(t * 5.5 - Double(index) * 0.8) + 1) / 2
          Circle()
            .fill(Theme.accent)
            .frame(width: 8, height: 8)
            .scaleEffect(0.65 + 0.35 * wave)
            .opacity(0.35 + 0.65 * wave)
        }
      }
    }
    .accessibilityHidden(true)
  }
}
