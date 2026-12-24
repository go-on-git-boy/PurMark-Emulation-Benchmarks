#!/bin/bash
# build.sh OUT.bin : builds the cartridge. Needs only Python 3.
set -e
S=$(cd "$(dirname "$0")" && pwd); O=$(realpath -m "${1:-Microvision Benchmark.bin}")
PYTHONDONTWRITEBYTECODE=1 python3 "$S/build.py" "$O" F749BBFD
