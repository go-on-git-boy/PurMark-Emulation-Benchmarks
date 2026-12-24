#!/bin/bash
# build.sh OUT.bin : makes the cartridge. Needs only Python 3. BOOT=videoart.zip says where the start file goes
set -e
S=$(cd "$(dirname "$0")" && pwd); O=$(realpath -m "${1:-VideoArt Benchmark.bin}"); B=$(realpath -m "${BOOT:-videoart.zip}")
PYTHONDONTWRITEBYTECODE=1 python3 "$S/build.py" "$O" "$B" 79E6A168
