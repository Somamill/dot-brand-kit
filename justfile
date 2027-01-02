set positional-arguments
set shell := ["sh", "-eu", "-c"]

# Compare a native iPhone or iPad screenshot with a project-owned reference.
snapshot reference capture:
    python3 "{{justfile_directory()}}/tools/native-snapshots/run.py" "$1" "$2"

# Compare a named screenshot exported from an existing XCTest result bundle.
snapshot-result result test_id label reference:
    python3 "{{justfile_directory()}}/tools/native-snapshots/result.py" "$1" "$2" "$3" "$4"
