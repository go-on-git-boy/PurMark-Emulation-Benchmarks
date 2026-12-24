#!/bin/bash
# build-crv.sh OUT.bin [-DPART=n] [-DTIME] : needs cc65, python3
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
cp names_v.h names.h; python3 gen.py crv tables.s
cc65 -t none --cpu 6502 -Or --static-locals -DBSSZP "$@" game.c -o game.s; for f in game tables start6502; do ca65 -t none --cpu 6502 $f.s -o $f.o; done
[ -n "$MAPF" ] && MM="-Ln $MAPF"; ld65 $MM -C ${CFG:-crv.cfg} -m map.txt start6502.o game.o tables.o none.lib -o "$O"; grep -A9 "^Segment list" map.txt; cd /; rm -r $B
