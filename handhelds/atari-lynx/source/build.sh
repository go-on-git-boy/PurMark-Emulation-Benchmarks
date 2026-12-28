#!/bin/bash
# build.sh OUT : makes the game from the files here. Needs llvm-mos (LLVM_MOS=its folder), cc65, python3
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; bash build_lynx.sh "$O"
