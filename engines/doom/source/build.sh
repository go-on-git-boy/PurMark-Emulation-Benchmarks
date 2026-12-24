#!/bin/bash
# build.sh [OUT.wad] : makes the game file. Ubuntu 24.04: python3 python3-numpy zdbsp
set -e; O=$(realpath -m "${1:-Doom Engine Benchmark.wad}"); cd "$(dirname "$0")"; python3 gen.py "$O" run.lmp
