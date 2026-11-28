import XCTest

@testable import StudyCraft

final class DiscoverCatalogTests: XCTestCase {
  private func deckJSON(
    id: String = "demo", folder: String = "Demo", files: [String] = ["Karten.md"], thumbnail: String? = nil
  ) -> String {
    let list = files.map { "\"\($0)\"" }.joined(separator: ",")
    let thumb = thumbnail.map { "\"\($0)\"" } ?? "null"
    return """
      {"id":"\(id)","title":"Demo","subtitle":"s","description":"d","language":"en","tags":["a"],
       "cardCount":2,"thumbnail":\(thumb),"folderName":"\(folder)","revision":1,"size":10,"files":[\(list)]}
      """
  }

  private func catalog(_ decks: [String]) -> Data {
    Data("{\"version\":1,\"decks\":[\(decks.joined(separator: ","))]}".utf8)
  }

  func testDecodesAValidCatalog() throws {
    let result = try DiscoverConfig.decode(catalog([deckJSON(thumbnail: "thumbnail.jpg")]))
    XCTAssertEqual(result.decks.count, 1)
    XCTAssertEqual(result.decks[0].languageName.isEmpty, false)
  }

  func testRejectsDecksThatWouldEscapeTheirFolder() throws {
    let bad = [
      deckJSON(id: "a", files: ["../../etc/passwd.md"]),
      deckJSON(id: "b", files: ["/absolute.md"]),
      deckJSON(id: "c", files: ["ok/../../x.md"]),
      deckJSON(id: "d", files: [".hidden.md"]),
      deckJSON(id: "e", files: ["script.sh"]),
      deckJSON(id: "f", files: ["Karten.md"], thumbnail: "../t.jpg"),
      deckJSON(id: "g", folder: "../Evil"),
      deckJSON(id: "h", folder: "a/b"),
      deckJSON(id: "i", folder: ".hidden"),
      deckJSON(id: "j", folder: "_StudyCraft"),
      deckJSON(id: "UPPER", folder: "Ok"),
      deckJSON(id: "has space", folder: "Ok"),
      deckJSON(id: "k", files: []),
    ]
    let good = deckJSON(id: "good", files: ["Europe/Karten.md", "Maps/map-ch.png"])
    let result = try DiscoverConfig.decode(catalog(bad + [good]))
    XCTAssertEqual(result.decks.map(\.id), ["good"])
  }

  func testFileURLEscapesSpacesAndUnicode() {
    let base = URL(string: "https://example.com/Discover/")!
    let url = DiscoverConfig.fileURL(base: base, deckID: "demo", path: "Level 1 – Easy/Frage ü.md")
    XCTAssertEqual(
      url.absoluteString,
      "https://example.com/Discover/decks/demo/Level%201%20%E2%80%93%20Easy/Frage%20%C3%BC.md")
  }
}

final class DiscoverInstallerTests: XCTestCase {
  private var base: URL!
  private var root: URL!

  override func setUpWithError() throws {
    let temp = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
    base = temp.appendingPathComponent("Discover", isDirectory: true)
    root = temp.appendingPathComponent("Lernordner", isDirectory: true)
    let deck = base.appendingPathComponent("decks/demo", isDirectory: true)
    try FileManager.default.createDirectory(
      at: deck.appendingPathComponent("Europe"), withIntermediateDirectories: true)
    try FileManager.default.createDirectory(at: root, withIntermediateDirectories: true)
    try "@studyCraft_List\n\nFrage\n---\nAntwort".write(
      to: deck.appendingPathComponent("Europe/Karten.md"), atomically: true, encoding: .utf8)
    try Data([1, 2, 3]).write(to: deck.appendingPathComponent("bild.png"))
  }

  override func tearDownWithError() throws {
    try? FileManager.default.removeItem(at: base.deletingLastPathComponent())
  }

  private func deck(files: [String]) -> DiscoverDeck {
    DiscoverDeck(
      id: "demo", title: "Demo", subtitle: "", description: "", language: "en", tags: [],
      cardCount: 1, thumbnail: nil, folderName: "Demo Deck", revision: 1, size: 0, files: files)
  }

  func testDownloadsAllFilesIntoTheStudyFolder() async throws {
    let progress = ProgressLog()
    try await DiscoverInstaller.install(
      deck(files: ["Europe/Karten.md", "bild.png"]), base: base, into: root
    ) { value in progress.add(value) }

    let installed = root.appendingPathComponent("Demo Deck")
    XCTAssertTrue(FileManager.default.fileExists(atPath: installed.appendingPathComponent("Europe/Karten.md").path))
    XCTAssertEqual(try Data(contentsOf: installed.appendingPathComponent("bild.png")), Data([1, 2, 3]))
    XCTAssertEqual(progress.values.last, 1)

    // The installed deck is a normal deck for the scanner.
    let library = FolderScanner.scan(root: root, cache: [:])
    XCTAssertEqual(library.cards.count, 1)
    XCTAssertEqual(library.decks.first?.name, "Demo Deck")
  }

  func testMissingFileLeavesNothingBehind() async throws {
    do {
      try await DiscoverInstaller.install(
        deck(files: ["Europe/Karten.md", "fehlt.png"]), base: base, into: root
      ) { _ in }
      XCTFail("expected an error")
    } catch {}
    XCTAssertFalse(FileManager.default.fileExists(atPath: root.appendingPathComponent("Demo Deck").path))
  }

  func testRefusesToOverwriteAnExistingFolder() async throws {
    try FileManager.default.createDirectory(
      at: root.appendingPathComponent("Demo Deck"), withIntermediateDirectories: true)
    do {
      try await DiscoverInstaller.install(deck(files: ["bild.png"]), base: base, into: root) { _ in }
      XCTFail("expected an error")
    } catch let error as DiscoverError {
      guard case .exists = error else { return XCTFail("wrong error \(error)") }
    }
  }
}

private final class ProgressLog: @unchecked Sendable {
  private let lock = NSLock()
  private var storage: [Double] = []
  func add(_ value: Double) {
    lock.lock()
    storage.append(value)
    lock.unlock()
  }
  var values: [Double] {
    lock.lock()
    defer { lock.unlock() }
    return storage
  }
}

@MainActor
final class DiscoverFilterTests: XCTestCase {
  private var apps: [AppModel] = []
  private func model() throws -> DiscoverModel {
    let json = """
      {"version":1,"decks":[
       {"id":"capitals","title":"Capitals of the World","subtitle":"Learn capitals","description":"Geography quiz","language":"en","tags":["Geography"],"cardCount":194,"thumbnail":null,"folderName":"Capitals","revision":1,"size":1,"files":["a.md"]},
       {"id":"schweiz","title":"Schweiz","subtitle":"Kantone und Hauptorte","description":"Allgemeinwissen","language":"de","tags":["Schweiz"],"cardCount":300,"thumbnail":null,"folderName":"Schweiz","revision":1,"size":1,"files":["a.md"]}]}
      """
    let temp = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
    try FileManager.default.createDirectory(at: temp, withIntermediateDirectories: true)
    try Data(json.utf8).write(to: temp.appendingPathComponent("catalog.json"))
    let app = AppModel()
    apps.append(app)  // DiscoverModel hält sein AppModel nur lose
    return DiscoverModel(app: app, base: temp)
  }

  func testFiltersByLanguageAndSearch() async throws {
    let discover = try model()
    await discover.load()
    XCTAssertEqual(discover.decks.count, 2)
    XCTAssertEqual(Set(discover.languages), ["en", "de"])

    discover.language = "de"
    XCTAssertEqual(discover.filtered.map(\.id), ["schweiz"])
    discover.language = nil

    discover.search = "geography"
    XCTAssertEqual(discover.filtered.map(\.id), ["capitals"])
    discover.search = "kantone"
    XCTAssertEqual(discover.filtered.map(\.id), ["schweiz"])
    discover.search = "hauptorte schweiz"
    XCTAssertEqual(discover.filtered.map(\.id), ["schweiz"])
    discover.search = "xyz"
    XCTAssertTrue(discover.filtered.isEmpty)
  }
}

final class DiscoverShelvesTests: XCTestCase {
  private func deck(
    _ id: String, categories: [String]? = nil, series: String? = nil, order: Int? = nil,
    added: String? = nil, featured: Bool? = nil, language: String = "de"
  ) -> DiscoverDeck {
    DiscoverDeck(
      id: id, title: id.capitalized, subtitle: "", description: "", language: language, tags: [],
      cardCount: 1, thumbnail: nil, folderName: id, revision: 1, size: 1, files: ["a.md"],
      categories: categories, series: series, seriesOrder: order, added: added, featured: featured)
  }

  private let categories = [
    DiscoverCategory(id: "geo", title: "Geografie", symbol: "globe", color: "#2E86DE"),
    DiscoverCategory(id: "quiz", title: "Quiz", symbol: "questionmark", color: "#E4572E"),
    DiscoverCategory(id: "leer", title: "Leer", symbol: "circle", color: "kaputt"),
  ]
  private let series = [DiscoverSeries(id: "pub", title: "Pubquiz", subtitle: nil)]

  private func shelves(_ decks: [DiscoverDeck]) -> DiscoverShelves {
    DiscoverShelves(decks: decks, categories: categories, series: series)
  }

  func testOldCatalogWithoutNewFieldsStillDecodesAndHasNoHome() throws {
    let json = """
      {"version":1,"decks":[{"id":"demo","title":"D","subtitle":"s","description":"d","language":"en",
       "tags":[],"cardCount":2,"thumbnail":null,"folderName":"Demo","revision":1,"size":10,"files":["a.md"]}]}
      """
    let catalog = try DiscoverConfig.decode(Data(json.utf8))
    XCTAssertEqual(catalog.decks.count, 1)
    XCTAssertTrue(catalog.categories.isEmpty)
    XCTAssertFalse(DiscoverShelves(decks: catalog.decks, categories: [], series: []).hasHome)
  }

  func testNewCatalogDecodesCategoriesSeriesAndDeckFields() throws {
    let json = """
      {"version":1,"decks":[{"id":"demo","title":"D","subtitle":"s","description":"d","language":"en",
       "tags":[],"cardCount":2,"thumbnail":null,"folderName":"Demo","revision":1,"size":10,"files":["a.md"],
       "categories":["geo","quiz"],"series":"pub","seriesOrder":3,"added":"2026-11-27","featured":true,"neu":1}],
       "categories":[{"id":"geo","title":"Geografie","symbol":"globe","color":"#2E86DE","deckCount":5}],
       "series":[{"id":"pub","title":"Pubquiz","subtitle":"x"}]}
      """
    let catalog = try DiscoverConfig.decode(Data(json.utf8))
    XCTAssertEqual(catalog.categories.map(\.id), ["geo"])
    XCTAssertEqual(catalog.categories[0].colorValue, 0x2E86DE)
    XCTAssertEqual(catalog.series.map(\.id), ["pub"])
    XCTAssertEqual(catalog.decks[0].categoryIDs, ["geo", "quiz"])
    XCTAssertEqual(catalog.decks[0].seriesOrder, 3)
    XCTAssertTrue(catalog.decks[0].isFeatured)
  }

  func testBrokenCategoryEntriesFallBackToTheFlatList() throws {
    let json = """
      {"version":1,"decks":[{"id":"demo","title":"D","subtitle":"s","description":"d","language":"en",
       "tags":[],"cardCount":2,"thumbnail":null,"folderName":"Demo","revision":1,"size":10,"files":["a.md"]}],
       "categories":[{"id":"geo"}],"series":"kaputt"}
      """
    let catalog = try DiscoverConfig.decode(Data(json.utf8))
    XCTAssertEqual(catalog.decks.count, 1)
    XCTAssertTrue(catalog.categories.isEmpty)
    XCTAssertTrue(catalog.series.isEmpty)
  }

  func testCategoriesNeedTwoDecksAndUnknownIDsAreIgnored() {
    let home = shelves([
      deck("a", categories: ["geo"]), deck("b", categories: ["geo", "quiz"]), deck("c", categories: ["unbekannt"]),
      deck("d"),
    ])
    XCTAssertEqual(home.visibleCategories.map(\.id), ["geo"])
    XCTAssertEqual(home.others.map(\.id), ["c", "d"])
    XCTAssertEqual(home.decks(in: categories[0]).map(\.id), ["a", "b"])
    XCTAssertEqual(home.mainCategory(of: deck("x", categories: ["unbekannt", "quiz"]))?.id, "quiz")
    XCTAssertNil(home.mainCategory(of: deck("y")))
  }

  func testEditionsCollapseIntoOneSeriesEntry() {
    let decks = [
      deck("x", categories: ["quiz"]),
      deck("p3", categories: ["quiz"], series: "pub", order: 3),
      deck("p1", categories: ["quiz"], series: "pub", order: 1),
      deck("y", categories: ["quiz"]),
    ]
    let entries = shelves(decks).entries(in: categories[1])
    XCTAssertEqual(entries.count, 3)
    guard case .series(let s, let editions) = entries[1] else { return XCTFail("Serie erwartet") }
    XCTAssertEqual(s.id, "pub")
    XCTAssertEqual(editions.map(\.id), ["p1", "p3"])
    // Eine einzelne Edition (zum Beispiel nach dem Sprachfilter) bleibt ein normales Deck.
    XCTAssertEqual(shelves([decks[1]]).entries(for: [decks[1]]).map(\.id), ["deck-p3"])
  }

  func testNewShelfShowsLatestDecksAndOnlyTheNewestEditionOfASeries() {
    let decks = [
      deck("alt", added: "2026-01-01"),
      deck("p1", series: "pub", order: 1, added: "2026-11-20"),
      deck("p2", series: "pub", order: 2, added: "2026-11-27"),
      deck("neu", added: "2026-11-27"),
      deck("ohne"),
    ]
    XCTAssertEqual(shelves(decks).newEntries.map(\.id), ["deck-p2", "deck-neu"])
    XCTAssertTrue(shelves([deck("ohne")]).newEntries.isEmpty)
  }

  func testSortAndFeatured() {
    let decks = [
      deck("b", categories: ["geo"], added: "2026-11-01", featured: true),
      deck("a", categories: ["geo"], added: "2026-11-20"),
    ]
    let home = shelves(decks)
    XCTAssertEqual(home.featured.map(\.id), ["b"])
    XCTAssertEqual(home.entries(in: categories[0], sort: .popular).map(\.id), ["deck-b", "deck-a"])
    XCTAssertEqual(home.entries(in: categories[0], sort: .newest).map(\.id), ["deck-a", "deck-b"])
    XCTAssertEqual(home.entries(in: categories[0], sort: .title).map(\.id), ["deck-a", "deck-b"])
  }

  // Der Katalog im Repository ist das, was die App wirklich lädt.
  func testRepositoryCatalogBuildsAHome() throws {
    let url = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
      .deletingLastPathComponent().appendingPathComponent("Discover/catalog.json")
    let catalog = try DiscoverConfig.decode(try Data(contentsOf: url))
    let home = DiscoverShelves(decks: catalog.decks, categories: catalog.categories, series: catalog.series)
    XCTAssertTrue(home.hasHome)
    XCTAssertFalse(home.featured.isEmpty)
    XCTAssertFalse(home.newEntries.isEmpty)
    let visible = Set(home.visibleCategories.map(\.id))
    for deck in catalog.decks {
      XCTAssertNotNil(home.mainCategory(of: deck), "\(deck.id) hat keine bekannte Kategorie")
      let listed = deck.categoryIDs.contains(where: visible.contains) || home.others.contains(deck)
      XCTAssertTrue(listed, "\(deck.id) taucht nirgends auf")
    }
    for category in home.visibleCategories {
      XCTAssertNotNil(category.colorValue, category.id)
      XCTAssertFalse(home.entries(in: category).isEmpty)
    }
  }
}
