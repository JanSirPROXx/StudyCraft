import SwiftUI

extension DiscoverCategory {
  var tint: Color { colorValue.map { Color(UIColor(hex: $0)) } ?? Theme.accent }
}

// Die Seite hinter einem Regal, einer Kachel oder einer Karte.
struct DiscoverRouteView: View {
  @Bindable var discover: DiscoverModel
  let route: DiscoverRoute

  var body: some View {
    switch route {
    case .deck(let deck): DiscoverDetailView(discover: discover, deck: deck)
    case .category(let category): DiscoverCategoryPage(discover: discover, category: category)
    case .series(let series): DiscoverSeriesPage(discover: discover, series: series)
    case .new: DiscoverNewPage(discover: discover)
    }
  }
}

// Die Startseite: Karussell, Neuheiten, Kategorien und ein Regal pro Kategorie.
struct DiscoverHomeView: View {
  let discover: DiscoverModel

  var body: some View {
    let shelves = discover.shelves
    VStack(alignment: .leading, spacing: 28) {
      if !shelves.featured.isEmpty {
        DiscoverHero(discover: discover, decks: shelves.featured)
      }
      let new = shelves.newEntries
      if new.count >= 3 {
        DiscoverShelf(discover: discover, title: "Neu", entries: new, route: .new)
      }
      DiscoverCategoryTiles(categories: shelves.visibleCategories)
      ForEach(shelves.visibleCategories) { category in
        DiscoverShelf(
          discover: discover, title: category.title,
          entries: Array(shelves.entries(in: category).prefix(10)), route: .category(category),
          symbol: category.symbol, tint: category.tint)
      }
      let others = shelves.others
      if !others.isEmpty {
        DiscoverShelf(
          discover: discover, title: "Weitere Decks",
          entries: shelves.entries(for: others), route: nil)
      }
    }
    .padding(.top, 4)
  }
}

// MARK: Karussell

private struct DiscoverHero: View {
  let discover: DiscoverModel
  let decks: [DiscoverDeck]
  @Environment(\.openDiscoverRoute) private var open
  @State private var selection: String?

  var body: some View {
    VStack(spacing: 10) {
      ScrollView(.horizontal, showsIndicators: false) {
        LazyHStack(spacing: 12) {
          ForEach(decks) { deck in
            Button { open(.deck(deck)) } label: { heroCard(deck) }
              .buttonStyle(.plain)
              .containerRelativeFrame(.horizontal) { width, _ in min(width * 0.92, 560) }
              .accessibilityIdentifier("hero-\(deck.id)")
          }
        }
        .scrollTargetLayout()
      }
      .scrollTargetBehavior(.viewAligned)
      .scrollPosition(id: $selection)
      .scrollClipDisabled()

      if decks.count > 1 {
        HStack(spacing: 6) {
          ForEach(decks) { deck in
            Circle()
              .fill(deck.id == (selection ?? decks.first?.id) ? Theme.textPrimary : Theme.textTertiary.opacity(0.4))
              .frame(width: 6, height: 6)
          }
        }
        .accessibilityHidden(true)
      }
    }
  }

  // Die Vorschaubilder tragen ihren Titel schon selbst, darum steht der Text unter dem Bild und nicht darauf.
  private func heroCard(_ deck: DiscoverDeck) -> some View {
    VStack(alignment: .leading, spacing: 0) {
      Thumbnail(url: discover.thumbnailURL(deck), title: deck.title)
        .aspectRatio(16.0 / 9.0, contentMode: .fit)
        .frame(maxWidth: .infinity)
        .clipped()
        .overlay(alignment: .topTrailing) {
          if discover.isInstalled(deck) { InstalledBadge().padding(10) }
        }
      VStack(alignment: .leading, spacing: 3) {
        if let category = discover.shelves.mainCategory(of: deck) {
          Text(category.title.uppercased())
            .font(.caption2.weight(.bold))
            .tracking(0.6)
            .foregroundStyle(category.tint)
        }
        Text(deck.title)
          .font(.headline)
          .foregroundStyle(Theme.textPrimary)
          .lineLimit(1)
        Text(deck.subtitle)
          .font(.subheadline)
          .foregroundStyle(Theme.textSecondary)
          .lineLimit(1)
      }
      .padding(.horizontal, 14)
      .padding(.vertical, 12)
      .frame(maxWidth: .infinity, alignment: .leading)
    }
    .background(Theme.card, in: RoundedRectangle(cornerRadius: 22, style: .continuous))
    .clipShape(RoundedRectangle(cornerRadius: 22, style: .continuous))
    .contentShape(RoundedRectangle(cornerRadius: 22, style: .continuous))
    .accessibilityElement(children: .ignore)
    .accessibilityLabel("\(deck.title). \(deck.subtitle)")
    .accessibilityAddTraits(.isButton)
  }
}

private struct InstalledBadge: View {
  var body: some View {
    Image(systemName: "checkmark.circle.fill")
      .font(.title3)
      .symbolRenderingMode(.palette)
      .foregroundStyle(.white, Theme.success)
      .accessibilityLabel("Geladen")
  }
}

// MARK: Kategorien

private struct DiscoverCategoryTiles: View {
  let categories: [DiscoverCategory]
  @Environment(\.openDiscoverRoute) private var open

  private let columns = [GridItem(.adaptive(minimum: 150, maximum: 260), spacing: 12)]

  var body: some View {
    VStack(alignment: .leading, spacing: 12) {
      Text("Kategorien")
        .font(.title3.weight(.bold))
        .accessibilityAddTraits(.isHeader)
      LazyVGrid(columns: columns, spacing: 12) {
        ForEach(categories) { category in
          Button { open(.category(category)) } label: { tile(category) }
            .buttonStyle(.plain)
            .accessibilityIdentifier("category-\(category.id)")
        }
      }
    }
  }

  private func tile(_ category: DiscoverCategory) -> some View {
    HStack(spacing: 10) {
      Image(systemName: category.symbol)
        .font(.title3.weight(.semibold))
        .frame(width: 28)
      Text(category.title)
        .font(.subheadline.weight(.bold))
        .multilineTextAlignment(.leading)
        .lineLimit(2)
      Spacer(minLength: 0)
    }
    .foregroundStyle(.white)
    .padding(.horizontal, 14)
    .frame(maxWidth: .infinity, minHeight: 64, alignment: .leading)
    .background(
      LinearGradient(
        colors: [category.tint, category.tint.opacity(0.72)], startPoint: .topLeading,
        endPoint: .bottomTrailing),
      in: RoundedRectangle(cornerRadius: 18, style: .continuous)
    )
    .contentShape(RoundedRectangle(cornerRadius: 18, style: .continuous))
  }
}

// MARK: Regale

struct DiscoverShelf: View {
  let discover: DiscoverModel
  let title: String
  let entries: [DiscoverEntry]
  let route: DiscoverRoute?
  var symbol: String?
  var tint: Color = Theme.accent
  @Environment(\.openDiscoverRoute) private var open

  var body: some View {
    VStack(alignment: .leading, spacing: 10) {
      HStack(alignment: .firstTextBaseline) {
        Group {
          if let symbol {
            Label(title, systemImage: symbol).labelStyle(TintedIconLabelStyle(tint: tint))
          } else {
            Text(title)
          }
        }
        .font(.title3.weight(.bold))
        .accessibilityAddTraits(.isHeader)
        Spacer()
        if let route {
          Button { open(route) } label: {
            HStack(spacing: 2) {
              Text("Alle")
              Image(systemName: "chevron.right").font(.caption.weight(.bold))
            }
            .font(.subheadline.weight(.semibold))
          }
          .accessibilityLabel("Alle in \(title) anzeigen")
        }
      }
      ScrollView(.horizontal, showsIndicators: false) {
        LazyHStack(alignment: .top, spacing: 12) {
          ForEach(entries) { entry in
            DiscoverEntryCard(discover: discover, entry: entry)
          }
        }
      }
      .scrollClipDisabled()
    }
  }
}

private struct TintedIconLabelStyle: LabelStyle {
  let tint: Color

  func makeBody(configuration: Configuration) -> some View {
    HStack(spacing: 4) {
      configuration.icon.font(.body.weight(.semibold)).foregroundStyle(tint).frame(width: 30)
      configuration.title
    }
  }
}

// Die kleine Karte im Regal: ein Deck oder eine Serie.
struct DiscoverEntryCard: View {
  let discover: DiscoverModel
  let entry: DiscoverEntry
  var width: CGFloat? = 200  // nil: so breit wie die Spalte
  @Environment(\.openDiscoverRoute) private var open

  var body: some View {
    Button {
      switch entry {
      case .deck(let deck): open(.deck(deck))
      case .series(let series, _): open(.series(series))
      }
    } label: {
      VStack(alignment: .leading, spacing: 8) {
        cover
          .aspectRatio(16.0 / 9.0, contentMode: .fit)
        VStack(alignment: .leading, spacing: 2) {
          Text(title)
            .font(.subheadline.weight(.semibold))
            .foregroundStyle(Theme.textPrimary)
            .lineLimit(2)
            .multilineTextAlignment(.leading)
          Text(detail)
            .font(.caption)
            .foregroundStyle(Theme.textSecondary)
            .lineLimit(1)
        }
      }
      .frame(width: width, alignment: .leading)
      .frame(maxWidth: width == nil ? .infinity : nil, alignment: .leading)
      .contentShape(Rectangle())
    }
    .buttonStyle(.plain)
    .accessibilityElement(children: .ignore)
    .accessibilityLabel("\(title). \(detail)")
    .accessibilityAddTraits(.isButton)
    .accessibilityIdentifier(identifier)
  }

  private var identifier: String {
    switch entry {
    case .deck(let deck): "discover-\(deck.id)"
    case .series(let series, _): "series-\(series.id)"
    }
  }

  private var title: String {
    switch entry {
    case .deck(let deck): deck.title
    case .series(let series, _): series.title
    }
  }

  private var detail: String {
    switch entry {
    case .deck(let deck):
      (deck.cardCount == 1 ? "1 Karte" : "\(deck.cardCount) Karten") + " · " + deck.language.uppercased()
    case .series(_, let editions):
      "\(editions.count) Editionen"
    }
  }

  @ViewBuilder private var cover: some View {
    switch entry {
    case .deck(let deck):
      Thumbnail(url: discover.thumbnailURL(deck), title: deck.title)
        .frame(maxWidth: .infinity)
        .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
        .overlay(alignment: .topTrailing) {
          if discover.isInstalled(deck) { InstalledBadge().padding(6) }
        }
    case .series(_, let editions):
      // Mehrere Karten hintereinander, damit man sieht: hier steckt mehr dahinter.
      ZStack {
        RoundedRectangle(cornerRadius: 14, style: .continuous)
          .fill(Theme.raised)
          .padding(.horizontal, 20)
          .offset(y: -10)
        RoundedRectangle(cornerRadius: 14, style: .continuous)
          .fill(Theme.field)
          .padding(.horizontal, 10)
          .offset(y: -5)
        Thumbnail(url: editions.last.flatMap(discover.thumbnailURL), title: "")
          .frame(maxWidth: .infinity)
          .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
      }
      .padding(.top, 10)
    }
  }
}

// MARK: Seiten

// Ein Raster aus Decks und Serien, wie die Liste ohne Kategorien.
private struct DiscoverEntryGrid: View {
  let discover: DiscoverModel
  let entries: [DiscoverEntry]
  @Environment(\.openDiscoverRoute) private var open

  private let columns = [GridItem(.adaptive(minimum: 320, maximum: 480), spacing: 14, alignment: .top)]

  var body: some View {
    LazyVGrid(columns: columns, spacing: 14) {
      ForEach(entries) { entry in
        switch entry {
        case .deck(let deck):
          DeckCard(discover: discover, deck: deck)
            .onTapGesture { open(.deck(deck)) }
            .accessibilityElement(children: .contain)
            .accessibilityAddTraits(.isButton)
            .accessibilityIdentifier("discover-\(deck.id)")
        case .series(let series, let editions):
          SeriesCard(discover: discover, series: series, editions: editions)
            .onTapGesture { open(.series(series)) }
            .accessibilityElement(children: .ignore)
            .accessibilityLabel("\(series.title), \(editions.count) Editionen")
            .accessibilityAddTraits(.isButton)
            .accessibilityIdentifier("series-\(series.id)")
        }
      }
    }
  }
}

private struct SeriesCard: View {
  let discover: DiscoverModel
  let series: DiscoverSeries
  let editions: [DiscoverDeck]

  var body: some View {
    VStack(alignment: .leading, spacing: 0) {
      Thumbnail(url: editions.last.flatMap(discover.thumbnailURL), title: series.title)
        .aspectRatio(16.0 / 9.0, contentMode: .fit)
        .frame(maxWidth: .infinity)
        .clipped()
      VStack(alignment: .leading, spacing: 3) {
        Text(series.title)
          .font(.headline)
          .foregroundStyle(Theme.textPrimary)
        if let subtitle = series.subtitle {
          Text(subtitle)
            .font(.subheadline)
            .foregroundStyle(Theme.textSecondary)
            .lineLimit(2)
            .multilineTextAlignment(.leading)
        }
        HStack(spacing: 6) {
          Image(systemName: "square.stack.3d.up.fill")
          Text("\(editions.count) Editionen")
        }
        .font(.footnote.weight(.medium))
        .foregroundStyle(Theme.accent)
        .padding(.top, 6)
      }
      .padding(14)
      .frame(maxWidth: .infinity, alignment: .leading)
    }
    .background(Theme.card, in: RoundedRectangle(cornerRadius: 20, style: .continuous))
    .clipShape(RoundedRectangle(cornerRadius: 20, style: .continuous))
    .contentShape(RoundedRectangle(cornerRadius: 20, style: .continuous))
  }
}

private struct DiscoverPageScroll<Content: View>: View {
  @ViewBuilder var content: Content

  var body: some View {
    ScrollView {
      VStack(alignment: .leading, spacing: 16) { content }
        .padding(.horizontal, 16)
        .padding(.bottom, 24)
        .frame(maxWidth: 1000)
        .frame(maxWidth: .infinity)
    }
    .background(Theme.background)
    .navigationBarTitleDisplayMode(.inline)
  }
}

struct DiscoverCategoryPage: View {
  @Bindable var discover: DiscoverModel
  let category: DiscoverCategory
  @State private var sort = DiscoverSort.popular

  var body: some View {
    DiscoverPageScroll {
      HStack(spacing: 14) {
        Image(systemName: category.symbol)
          .font(.title.weight(.semibold))
          .foregroundStyle(.white)
          .frame(width: 56, height: 56)
          .background(category.tint, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
          .accessibilityHidden(true)
        VStack(alignment: .leading, spacing: 2) {
          Text(category.title)
            .font(.title2.weight(.bold))
          let count = discover.shelves.decks(in: category).count
          Text(count == 1 ? "1 Deck" : "\(count) Decks")
            .font(.subheadline)
            .foregroundStyle(Theme.textSecondary)
        }
        Spacer()
        Picker("Sortieren", selection: $sort) {
          ForEach(DiscoverSort.allCases) { Text($0.label).tag($0) }
        }
        .pickerStyle(.menu)
      }
      DiscoverEntryGrid(
        discover: discover, entries: discover.shelves.entries(in: category, sort: sort))
    }
    .navigationTitle(category.title)
  }
}

struct DiscoverSeriesPage: View {
  @Bindable var discover: DiscoverModel
  let series: DiscoverSeries

  var body: some View {
    DiscoverPageScroll {
      VStack(alignment: .leading, spacing: 4) {
        Text(series.title)
          .font(.title2.weight(.bold))
        if let subtitle = series.subtitle {
          Text(subtitle)
            .font(.subheadline)
            .foregroundStyle(Theme.textSecondary)
        }
      }
      // Zehn Editionen untereinander wären endlos; ein kompaktes Raster zeigt mehr auf einmal.
      LazyVGrid(
        columns: [GridItem(.adaptive(minimum: 160, maximum: 240), spacing: 14, alignment: .top)],
        spacing: 18
      ) {
        ForEach(discover.shelves.editions(of: series)) { deck in
          DiscoverEntryCard(discover: discover, entry: .deck(deck), width: nil)
        }
      }
    }
    .navigationTitle(series.title)
  }
}

struct DiscoverNewPage: View {
  @Bindable var discover: DiscoverModel

  var body: some View {
    DiscoverPageScroll {
      Text("Neu")
        .font(.title2.weight(.bold))
      DiscoverEntryGrid(discover: discover, entries: discover.shelves.newEntries)
    }
    .navigationTitle("Neu")
  }
}
