#!/bin/bash
# build.sh OUT : makes the game from the files here. Needs Open Watcom 2 (WATCOM=its folder), nasm, python3
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; bash build_ws.sh "$O"
