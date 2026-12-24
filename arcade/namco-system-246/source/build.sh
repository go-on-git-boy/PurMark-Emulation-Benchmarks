#!/bin/bash
# build.sh [OUTDIR] [-DPART=n] : needs python3 and docker (for the ps2dev tools), or the ps2dev tools themselves with PS2DEV and PS2SDK set
set -e
cd "$(dirname "$0")"; O=${1:-../roms}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 -I gen.py > data.h; python3 -I letters.py > font.h; python3 -I sound.py > samples.h
set -- -DMACHINE='"SYSTEM 246 BENCHMARK"' "$@"
if [ -n "$PS2DEV" ]; then sh compile.sh "$@"; else docker run --rm -v "$T":/o -w /o ps2dev/ps2dev@sha256:5cc2274c1643a09865c0ca33a5e76b92bac233c41bb35838f545de19e5d814ff sh compile.sh "$@"; fi
mkdir -p "$O/arcadedefs" "$O/arcaderoms"; python3 -I card.py game.elf "$O/arcaderoms/bench246.zip" "$O/arcadedefs/bench246.arcadedef"; ls -l "$O"/*; cd /; rm -rf "$T"
