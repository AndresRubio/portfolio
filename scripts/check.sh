#!/bin/sh
# The repository's check: run it before pushing. CI runs it too.
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
node --check "$repo/script.js"
python3 -I "$repo/scripts/check_page.py"
