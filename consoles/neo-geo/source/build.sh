#!/bin/bash
# build.sh OUT : makes the game from the files here. Needs gcc-m68k-linux-gnu, sdcc (sdasz80), python3
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; bash build_neogeo.sh "$O"
