#!/bin/bash
# build.sh OUT : makes the game from the files here. Needs sdcc, python3
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; bash build_ngpc.sh "$O"
