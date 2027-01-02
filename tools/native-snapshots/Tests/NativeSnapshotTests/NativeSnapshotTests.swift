import AppKit
import Foundation
import SnapshotTesting
import XCTest

final class NativeSnapshotTests: XCTestCase {
    func testNativeCapture() throws {
        let environment = ProcessInfo.processInfo.environment
        let capturePath = try XCTUnwrap(environment["DOT_SNAPSHOT_CAPTURE"])
        let reference = URL(fileURLWithPath: try XCTUnwrap(environment["DOT_SNAPSHOT_REFERENCE"]))
        let capture = try XCTUnwrap(NSImage(contentsOfFile: capturePath), "Unreadable capture")
        _ = try XCTUnwrap(NSImage(contentsOf: reference), "Unreadable reference")
        let scenario = reference.lastPathComponent.dropLast(".native.png".count)

        let failure = verifySnapshot(
            of: capture,
            as: .image,
            named: "native",
            record: .never,
            snapshotDirectory: reference.deletingLastPathComponent().path,
            testName: String(scenario)
        )
        if let failure {
            XCTFail(failure)
        }
    }
}
