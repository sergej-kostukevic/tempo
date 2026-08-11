#!/usr/bin/env bash
# Renders a tournament directory (final_ranking.csv + tournament.yaml) as a
# standings table via ranking.py. Defaults to the sole subdirectory under
# data/ if there's only one; pass a tournament directory as $1 to pick one.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

python3 "$DIR/ranking.py" "$@"
