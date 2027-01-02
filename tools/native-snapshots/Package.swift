// swift-tools-version: 6.0
import PackageDescription

let package = Package(
    name: "DotNativeSnapshots",
    platforms: [.macOS(.v14)],
    dependencies: [
        .package(url: "https://github.com/pointfreeco/swift-snapshot-testing.git", exact: "1.19.1")
    ],
    targets: [
        .testTarget(
            name: "NativeSnapshotTests",
            dependencies: [.product(name: "SnapshotTesting", package: "swift-snapshot-testing")]
        )
    ]
)
