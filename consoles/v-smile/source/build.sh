#!/bin/bash
# build.sh OUT : makes the game from the files here. Needs gcc, python3 with pycparser
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; bash build_vsmile.sh "$O"
