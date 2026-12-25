#!/bin/bash
# build.sh [OUT.bin] [-DPART=n] [-DTIMES] : needs python3 with pycparser, and gcc for its preprocessor. Writes the program and, beside it, our control program for the processor: alto2_cpu.zip
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../xerox-alto-benchmark.bin}"); shift || true; python3 make.py "$O" "$@" && python3 firmware.py "$(dirname "$O")/alto2_cpu.zip"
