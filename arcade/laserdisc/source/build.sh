#!/bin/bash
# build.sh OUT [RECORDING] : the disc game's folder; with RECORDING (see NOTES.md, "Build") the film too. Ubuntu 24.04: python3, python3-numpy, ffmpeg
set -e; O=$(realpath -m "$1"); G="$O/system/DirkSimple/data/games/benchmark"; mkdir -p "$G"
R=${2:+$(realpath "$2")}; cd "$(dirname "$(realpath "$0")")"; python3 gen.py "$G"; cp game.lua "$G/"
if [ -n "$R" ]; then python3 list.py "$R"; python3 film.py "$R" "$R/vi.raw" "$O/benchmark.ogv"; fi
