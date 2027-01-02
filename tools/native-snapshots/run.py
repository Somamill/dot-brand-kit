"""Run the pinned Swift image comparator with SSD-backed build and log files."""

from collections import deque
import os
from pathlib import Path
import re
import subprocess
import sys


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: just snapshot <scenario.native.png> <native-capture.png>")

    reference, capture = (Path(argument).resolve() for argument in sys.argv[1:])
    if not reference.is_file() or not capture.is_file():
        sys.exit("Both the approved reference and the new capture must exist.")
    if reference == capture:
        sys.exit("The reference and capture must be separate files.")
    if not re.fullmatch(r"[A-Za-z0-9_-]+\.native\.png", reference.name) or capture.suffix.lower() != ".png":
        sys.exit("Use <scenario>.native.png for the reference and a PNG capture.")

    launcher = Path.home() / ".local/bin/project-storage"
    env = {**os.environ, "DOT_SNAPSHOT_REFERENCE": str(reference), "DOT_SNAPSHOT_CAPTURE": str(capture)}
    scratch = Path(subprocess.check_output([launcher, "new", "dot-native-snapshot-check"], text=True).strip())
    log = scratch / "snapshot.log"
    env["TMPDIR"] = str(scratch)
    env["SNAPSHOT_ARTIFACTS"] = str(scratch / "artifacts")
    with log.open("w") as output:
        result = subprocess.run(
            ["swift", "test", "--package-path", str(Path(__file__).resolve().parent),
             "--scratch-path", str(scratch / "build"), "--force-resolved-versions", "--filter", "NativeSnapshotTests/testNativeCapture"],
            env=env, stdout=output, stderr=subprocess.STDOUT,
        )
    if result.returncode:
        with log.open() as output:
            sys.stderr.writelines(deque(output, maxlen=24))
    print(f"Native snapshot {'passed' if result.returncode == 0 else 'failed'} ({log})", flush=True)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
