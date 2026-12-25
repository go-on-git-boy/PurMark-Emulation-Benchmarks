#!/bin/bash
# build.sh [OUT.pgm] [-DPART=n] [-DTIMES] : needs python3 with pycparser, and gcc for its preprocessor
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Signetics 2650 Benchmark.pgm}"); shift || true; python3 make.py "$O" "$@"
