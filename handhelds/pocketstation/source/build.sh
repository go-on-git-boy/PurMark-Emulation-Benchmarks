#!/bin/bash
# build.sh OUT.mcr : the game on a memory card, the start program for emulators beside it
set -e; exec python3 -B "$(dirname "$0")/build.py" "$1"
