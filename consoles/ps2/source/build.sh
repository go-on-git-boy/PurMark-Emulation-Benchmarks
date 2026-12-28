#!/bin/bash
# build.sh OUT.elf [-D..] : builds the PlayStation 2 Benchmark from the files here, with ps2sdk's Docker image (digest below).
# -DPART=0 to 3 repeats one scene without an end, for measuring.
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); shift
python3 track.py music.adp track.bin
docker run --rm -e VOLUME=0x3FFF -v "$PWD:/source" -w /source ps2dev/ps2dev@sha256:5cc2274c1643a09865c0ca33a5e76b92bac233c41bb35838f545de19e5d814ff sh compile.sh "$@"
cp game.elf "$O"
