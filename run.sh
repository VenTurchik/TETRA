#!/bin/sh
project_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || exit 1
PYTHONPATH="$project_dir${PYTHONPATH:+:$PYTHONPATH}" \
    exec python3 -B -m src.main "$@"
