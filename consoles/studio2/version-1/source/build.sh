#!/bin/bash
# build.sh OUT.st2 : makes the game. Needs only Python 3. BOOT=studio2.zip makes the start file too
set -e
O=$(realpath -m "$1"); cd "$(dirname "$0")"
python3 build.py "$O"
if [ -n "$BOOT" ]; then python3 mkstart.py "$BOOT"; fi
