#!/bin/bash
# build.sh OUT : makes the game from the files here. Needs v810-gcc (github.com/jbrandwood/v810-gcc, commit 7d37f0e), python3
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; bash build_pcfx.sh "$O"
