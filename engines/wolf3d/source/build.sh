#!/bin/bash
# build.sh OUTFOLDER : Ubuntu 24.04 with python3 and numpy; makes "Wolf Engine Benchmark.pk3" and wolf3d.bin
set -e; python3 "$(cd "$(dirname "$0")"; pwd)/gen.py" "$1"; ls -l "$1"
