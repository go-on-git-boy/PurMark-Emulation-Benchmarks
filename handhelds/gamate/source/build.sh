#!/bin/bash
# build.sh "Gamate Benchmark.zip" [GAME.bin] : needs python3 with numpy and Pillow, and ca65/ld65 (package cc65); the
# show's places and tune are in tools/show
set -e; O=$(realpath -m "$1"); G=${2:+$(realpath -m "$2")}; cd "$(dirname "$0")"; T=$(mktemp -d)
python3 -B build.py "$T/game.bin"
printf 'MEMORY { ROM: start=$F000, size=$0FFA, type=ro, fill=yes, fillval=$00, file=%%O; V: start=$FFFA, size=6, type=ro, file=%%O; }\nSEGMENTS { CODE: load=ROM, type=ro; VECTORS: load=V, type=ro; }\n' > "$T/boot.cfg"
ca65 boot.s -o "$T/boot.o"; ld65 -C "$T/boot.cfg" -o "$T/boot.bin" "$T/boot.o"
python3 -B pack.py "$T/game.bin" "$T/boot.bin" ../../.. "$O"
[ -z "$G" ] || cp "$T/game.bin" "$G"
rm -r "$T"
