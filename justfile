set positional-arguments
set shell := ["sh", "-eu", "-c"]

# Compare a native iPhone or iPad screenshot with a project-owned reference.
snapshot reference capture:
    python3 "{{justfile_directory()}}/tools/native-snapshots/run.py" "$1" "$2"
