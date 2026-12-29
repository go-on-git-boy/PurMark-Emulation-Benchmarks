#!/bin/bash
# build.sh OUT.cue : makes the game from the files here: the .cue, the .iso beside it and kick34005.A500, our own start file. Needs gcc-m68k-linux-gnu, genisoimage, python3
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; bash build_cdtv.sh "$O"
