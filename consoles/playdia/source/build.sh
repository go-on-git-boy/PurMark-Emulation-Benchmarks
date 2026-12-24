#!/bin/bash
# build.sh PS1-CORE PS1-GAME.cue OUT.cue : plays our PlayStation benchmark in an emulator, takes its pictures and sound and writes them as a Playdia disc
# Needs gcc, python3 with numpy and Pillow, and a PlayStation core for this computer (used: PCSX ReARMed) with the PlayStation benchmark, version 3
set -e; C=$(realpath "$1"); G=$(realpath "$2"); O=$(realpath -m "$3"); cd "$(dirname "$0")"; T=${TMP_DIR:-$(mktemp -d)}; mkdir -p $T/rec
[ -s $T/rec/info.txt ] || python3 record.py "$C" "$G" 2800 $T/rec
N=$(python3 film.py $T/rec 261 $T); gcc -O2 -ffp-contract=off -o $T/disc disc.c -lm; B="${O%.cue}.bin"; $T/disc $T/pictures.raw $T/sound.raw $N "$B"
printf 'FILE "%s" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n' "$(basename "$B")" > "$O"; echo "temporary files: $T"
