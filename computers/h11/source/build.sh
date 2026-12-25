#!/bin/bash
# build.sh [OUT.lda] [-DPART=n] [-DTIMES] : needs python3 with pycparser, and gcc for its preprocessor
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../heathkit-h11-benchmark.lda}"); shift || true; python3 make.py "$O" "$@"
