#!/bin/bash
# build.sh OUT.cue : makes the game from the files here: the .cue, the .bin beside it and kick40060.CD32, our own start file. Needs gcc-m68k-linux-gnu, genisoimage, python3
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; bash build_cd32.sh "$O"
