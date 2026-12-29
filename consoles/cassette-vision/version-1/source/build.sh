#!/bin/bash
# build.sh OUT.bin777 : builds the program and, beside it, the pictures (OUT.ptn777). Needs only Python 3.
set -e
S=$(cd "$(dirname "$0")" && pwd); O=${1:-Cassette Vision Benchmark.bin777}
PYTHONDONTWRITEBYTECODE=1 python3 "$S/game.py" "${O%.bin777}" 3A0D3344
