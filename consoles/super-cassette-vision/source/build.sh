#!/bin/bash
# build.sh OUT.bin : makes the game (and the same for EmuSCV beside it, OUT.cart). Needs Python 3 with numpy. BOOT=scv.zip makes the start file too
set -e
S=$(cd "$(dirname "$0")" && pwd); export PYTHONDONTWRITEBYTECODE=1
python3 "$S/build.py" "$1" 38E01A80
if [ -n "$BOOT" ]; then python3 "$S/mkstart.py" "$BOOT"; fi
