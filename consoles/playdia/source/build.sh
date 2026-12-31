#!/bin/bash
# build.sh OUT.cue : the show as a film (film.py), then the disc (disc.c). Needs gcc, ffmpeg, python3 with numpy, scipy and Pillow, and tools/ prepared
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; T=$(mktemp -d); trap 'rm -r "$T"' EXIT
N=$(PYTHONDONTWRITEBYTECODE=1 python3 film.py "$T"); gcc -O2 -ffp-contract=off -o "$T/disc" disc.c -lm; B="${O%.cue}.bin"; "$T/disc" "$T/pictures.raw" "$T/sound.raw" $N "$B"
printf 'FILE "%s" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n' "$(basename "$B")" > "$O"
