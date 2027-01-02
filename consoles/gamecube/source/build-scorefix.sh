#!/bin/bash
# Separate build that fills pics/secs so finish() can compute a score.
# Default build.sh stays unchanged and keeps SAME RUN CHECK DF72F8B4.
set -e
cd "$(dirname "$0")"
OUT=${1:-../GameCube-Benchmark-scorefix.dol}
bash build.sh "$OUT" -DPURMARK_SCORE_FIX
