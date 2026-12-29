#!/bin/bash
# build.sh OUT.bin : makes the game (and the same for EmuSCV beside it, OUT.cart). Needs only Python 3. BOOT=scv.zip makes the start file too
set -e
O=$(realpath -m "$1"); cd "$(dirname "$0")"
python3 build.py "$O"
if [ -n "$BOOT" ]; then python3 mkstart.py "$BOOT"; fi
