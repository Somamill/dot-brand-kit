"""Compare a single named XCTest screenshot attachment with its reference."""

import json
from pathlib import Path
import subprocess
import sys


def main():
    if len(sys.argv) != 5:
        sys.exit("Usage: dot-snapshot-result <bundle.xcresult> <test-id> <attachment> <reference.png>")
    result, test_id, label, reference = sys.argv[1:]
    bundle = Path(result).resolve()
    if not bundle.is_dir() or bundle.suffix != ".xcresult":
        sys.exit("An existing XCTest result bundle is required.")

    storage = Path.home() / ".local/bin/project-storage"
    scratch = Path(subprocess.check_output([storage, "new", "dot-native-attachments"], text=True).strip())
    subprocess.run(
        ["xcrun", "xcresulttool", "export", "attachments", "--path", str(bundle),
         "--output-path", str(scratch), "--test-id", test_id],
        check=True,
    )
    manifest = json.loads((scratch / "manifest.json").read_text())
    matches = []
    for test in manifest:
        for item in test["attachments"]:
            name = item["suggestedHumanReadableName"]
            path = (scratch / item["exportedFileName"]).resolve()
            if (name == label or name.startswith((label + "_", label + "."))) and path.suffix.lower() == ".png":
                if path.parent != scratch.resolve():
                    sys.exit("Attachment path escaped the export directory.")
                matches.append(path)
    if len(matches) != 1:
        sys.exit(f"Expected one PNG attachment named {label}; found {len(matches)}. Export: {scratch}")
    return subprocess.run(
        [sys.executable, str(Path(__file__).with_name("run.py")), reference, str(matches[0])]
    ).returncode


if __name__ == "__main__":
    sys.exit(main())
