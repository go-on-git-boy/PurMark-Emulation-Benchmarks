#!/bin/bash
# build.sh OUT.bin777 : builds the program and, beside it, the pictures (OUT.ptn777). Needs Python 3 with numpy and Pillow.
set -e
S=$(cd "$(dirname "$0")" && pwd); O=${1:-Cassette Vision Benchmark.bin777}
PYTHONDONTWRITEBYTECODE=1 python3 "$S/game.py" "${O%.bin777}" 146C7A6D
