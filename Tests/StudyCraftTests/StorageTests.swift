import XCTest

@testable import StudyCraft

final class StorageCopyTests: XCTestCase {
  private var base: URL!

  override func setUpWithError() throws {
    base = FileManager.default.temporaryDirectory.appendingPathComponent("storage-\(UUID().uuidString)")
    try FileManager.default.createDirectory(at: base, withIntermediateDirectories: true)
  }

  override func tearDown() {
    try? FileManager.default.removeItem(at: base)
    super.tearDown()
  }

  private func write(_ text: String, _ path: String, in root: URL) throws {
    let url = root.appendingPathComponent(path)
    try FileManager.default.createDirectory(
      at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
    try text.write(to: url, atomically: true, encoding: .utf8)
  }

  private func read(_ path: String, in root: URL) -> String? {
    try? String(contentsOf: root.appendingPathComponent(path), encoding: .utf8)
  }

  func testCopiesDecksAndLooseFilesButNotHiddenOnes() throws {
    let source = base.appendingPathComponent("a")
    let target = base.appendingPathComponent("b")
    try write("@studyCraft\nF\n---\nB", "Deck/Thema/Karte.md", in: source)
    try write("@studyCraft\nF\n---\nB", "Lose.md", in: source)
    try write("x", ".DS_Store", in: source)

    let summary = try StorageCopy.copyContents(from: source, to: target)
    XCTAssertEqual(summary, StorageCopy.Summary(copied: 2, skipped: 0))
    XCTAssertNotNil(read("Deck/Thema/Karte.md", in: target))
    XCTAssertNotNil(read("Lose.md", in: target))
    XCTAssertNil(read(".DS_Store", in: target))
    XCTAssertNotNil(read("Deck/Thema/Karte.md", in: source), "am alten Ort bleibt alles liegen")
  }

  func testNeverOverwritesWhatIsAlreadyThere() throws {
    let source = base.appendingPathComponent("a")
    let target = base.appendingPathComponent("b")
    try write("neu", "Deck/Karte.md", in: source)
    try write("alt", "Deck/Karte.md", in: target)
    try write("neu", "Anderes/Karte.md", in: source)

    let summary = try StorageCopy.copyContents(from: source, to: target)
    XCTAssertEqual(summary, StorageCopy.Summary(copied: 1, skipped: 1))
    XCTAssertEqual(read("Deck/Karte.md", in: target), "alt")
    XCTAssertEqual(read("Anderes/Karte.md", in: target), "neu")
  }

  func testProgressFolderIsMergedNotSkipped() throws {
    let source = base.appendingPathComponent("a")
    let target = base.appendingPathComponent("b")
    try write("eigenes", "\(ProgressFiles.folderName)/device-A.json", in: source)
    try write("fremdes", "\(ProgressFiles.folderName)/device-B.json", in: target)
    try write("alt", "\(ProgressFiles.folderName)/device-A.json", in: target)

    let summary = try StorageCopy.copyContents(from: source, to: target)
    XCTAssertEqual(summary, StorageCopy.Summary(copied: 0, skipped: 0), "der Fortschritt zählt nicht als Deck")
    XCTAssertEqual(read("\(ProgressFiles.folderName)/device-B.json", in: target), "fremdes")
    XCTAssertEqual(read("\(ProgressFiles.folderName)/device-A.json", in: target), "alt")
  }

  func testCreatesMissingDestination() throws {
    let source = base.appendingPathComponent("a")
    try write("x", "Deck/Karte.md", in: source)
    let target = base.appendingPathComponent("neu/ordner")
    _ = try StorageCopy.copyContents(from: source, to: target)
    XCTAssertNotNil(read("Deck/Karte.md", in: target))
  }
}

@MainActor
final class AppStorageModeTests: XCTestCase {
  private var models: [AppModel] = []

  // Die Tests laufen in der App selbst und teilen sich ihre Einstellungen: was vorher gespeichert war, kommt
  // danach zurück, sonst stünde die App im Simulator nach jedem Testlauf wieder auf dem Willkommensbildschirm.
  private let keys = ["useAppStorage", "rootBookmark"]
  private var saved: [String: Any] = [:]

  override func setUp() {
    super.setUp()
    saved = [:]
    for key in keys {
      saved[key] = UserDefaults.standard.object(forKey: key)
      UserDefaults.standard.removeObject(forKey: key)
    }
  }

  override func tearDown() {
    for key in keys {
      if let value = saved[key] {
        UserDefaults.standard.set(value, forKey: key)
      } else {
        UserDefaults.standard.removeObject(forKey: key)
      }
    }
    super.tearDown()
  }

  func testFreshInstallHasNoStorageYet() async {
    let model = AppModel(quizHistory: QuizHistoryStore(url: nil))
    models.append(model)
    await model.restore()
    XCTAssertNil(model.rootURL)
    XCTAssertFalse(model.usesAppStorage)
  }

  func testRestoreOpensTheAppFolderWhenChosenBefore() async {
    UserDefaults.standard.set(true, forKey: "useAppStorage")
    let model = AppModel(quizHistory: QuizHistoryStore(url: nil))
    models.append(model)
    await model.restore()
    XCTAssertTrue(model.usesAppStorage)
    XCTAssertEqual(model.rootURL, AppModel.appStorageURL)
    XCTAssertEqual(model.rootName, "In der App")
    var isDirectory: ObjCBool = false
    XCTAssertTrue(FileManager.default.fileExists(atPath: AppModel.appStorageURL.path, isDirectory: &isDirectory))
    XCTAssertTrue(isDirectory.boolValue)
  }
}
