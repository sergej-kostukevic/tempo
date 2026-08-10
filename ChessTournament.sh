#!/usr/bin/env bash
# Renders a final ranking CSV (start_no, name, score) as a ranking table via ranking.py.
# Defaults to data/final_ranking.csv; pass a path as $1 to use a different file.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="$DIR/data"
FILE="${1:-$DATA_DIR/final_ranking.csv}"

python3 "$DIR/ranking.py" "$FILE"