# Native iPhone and iPad snapshots

Use the shared Just recipe with dict., inei., narai., sovo., yomiba., or yume. The recipe compares device captures with the app's own approved references using Swift Snapshot Testing 1.19.1. It runs on the development Mac and adds no dependency to the shipping app.

1. Run the app's existing native UI test with deterministic test data. Use one approved simulator by UDID, one destination and serial testing. Capture only after the app asserts the expected screen is ready. A test can save an XCTest screenshot attachment for export from its result bundle.
2. Store reviewed references in the app repository. Use a separate directory per device and capture environment. Name each reference `<scenario>.native.png`, using letters, digits, underscores, or hyphens in the scenario.
3. Compare each new PNG from the same device, runtime, appearance, locale and text size. The runner exits nonzero on a difference and keeps the full log and visual artifacts on Project Storage.

```sh
just --justfile /path/to/dot-brand-kit/justfile snapshot \
  "$PWD/Snapshots/iPhone/library.native.png" "$PWD/captures/iPhone/library.png"
just --justfile /path/to/dot-brand-kit/justfile snapshot \
  "$PWD/Snapshots/iPad/library.native.png" "$PWD/captures/iPad/library.png"
```

Use the same capture bounds and fixed test data. When comparing a full screenshot, normalize moving UI such as the status bar in the app's QA harness. Review intentional differences before replacing the reference. Compare native layout and appearance here, and use the app's normal XCTest assertions and device checks for interaction, accessibility and motion.

Requirements are Xcode's Swift toolchain, Just, Python 3 and the Mac Development Tools Project Storage launcher. Run the recipe locally. It does not enable hosted workflows or require an external screenshot service.

## Compare an XCTest attachment

Set the screenshot attachment's name and `.keepAlways` lifetime in the UI test.
Then compare exactly one matching PNG from the result bundle:

```sh
just snapshot-result /path/to/Tests.xcresult 'LibraryVisualTests/testCapture()' \
  dot-visual-library /path/to/library.native.png
```

Run the focused test once per device and keep the result bundles separate. The
comparison rejects a missing attachment or multiple matching attachments.

When a portrait capture includes transient simulator UI above the app content,
set `DOT_SNAPSHOT_IGNORE_TOP` to the reviewed height of that status-bar region in
pixels (1–200). The comparator masks the same rows in both files with libvips.
Keep a clean reference with those rows masked, use the same setting for both
runs, and leave the app content below the mask in the comparison.
