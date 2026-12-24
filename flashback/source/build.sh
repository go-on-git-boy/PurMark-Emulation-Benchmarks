#!/bin/bash
# build.sh OUTFOLDER : Ubuntu 24.04 with python3 and numpy; makes the folder with all files of the game
set -e; python3 "$(cd "$(dirname "$0")"; pwd)/gen.py" "$1"; ls -l "$1"
