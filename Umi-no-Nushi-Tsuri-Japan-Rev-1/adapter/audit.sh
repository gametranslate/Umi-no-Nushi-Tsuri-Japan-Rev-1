#!/bin/bash
# audit.sh <file changes> <tag> : đồng bộ, apply, build, kiểm
set -e
python3 adapter/sync.py "$1" "$3"; python3 tools/lean.py apply "$1" --tag "$2" | head -1; python3 adapter/finish.py; python3 adapter/playtest.py all | tail -1
