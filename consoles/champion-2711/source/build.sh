#!/bin/bash
# build.sh : makes "../Champion 2711 Benchmark.bin" and "../start-file/unichamp.zip". Needs python3 only
set -e; cd "$(dirname "$0")"; mkdir -p ../start-file; python3 -B build.py "../Champion 2711 Benchmark.bin" ../start-file/unichamp.zip
