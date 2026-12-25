#!/bin/bash
# cut.sh DREAMCAST_SOURCE OUTDIR : all pictures the Game Boy Advance needs, cut out of the Dreamcast benchmark (needs gcc, python3)
set -e; O=$(realpath -m "$2"); D=$(realpath "$1"); cd "$(dirname "$0")"; bash prep.sh "$D"; python3 marks.py "$D"; gcc -O3 -w -fno-strict-aliasing host.c -o cutter -lm; mkdir -p "$O"/{0,1,2,3}
{ for i in 0 1 2 3 4 5; do printf 'h%d %x 2 6 %d 599 -1 -1\n' $i $((1<<(20+i))) $i; done; echo "screen 4000400 0 6 3 599 -1 -1"; echo "far 18 2 12 6 599 -1 -1"; echo "sky 2 0 60 0 599 -1 -1"; } > "$O/0/list"
{ for i in 0 1 2 3 4 5; do printf 't%d %x 2 3 %d 599 -1 -1\n' $i $((1<<(20+i))) $((i%3)); done; echo "screen 4000400 0 12 5 599 -1 -1"; echo "gate 10 0 12 11 599 -1 -1"; echo "sky 6 0 60 0 599 -1 -1"; for p in $(seq 0 19); do echo "teeth$p 4 2 1000 0 599 $(python3 -c "print(300+$p*.375)") -1"; done; } > "$O/1/list"
{ echo "room 2002 0 8 0 599 -1 -1"; echo "com 2004 80000000 4 1 599 -1 -1"; echo "laugh 2008 80000000 5 180 599 -1 -1"; echo "cats 810 0 4 2 599 -1 -1"; } > "$O/2/list"
{ echo "pit 80 0 3 1 599 -1 -1"; echo "back 6c4e 0 6 0 599 -1 -1"; for i in 0 1 2 3 4 5 6; do printf 'k%d %x 80000000 6 %d 599 -1 -1\n' $i $(((1<<(20+i))|0x4000)) $((i%6)); done; for i in 0 1 2 3; do printf 'p%d %x 80000000 4 %d 599 -1 -1\n' $i $(((1<<(27+i))|0x4000)) $i; done; } > "$O/3/list"
for p in 0 1 2 3; do ./cutter $p "$O/$p" "$O/$p/list" & done; wait; ./cutter 4 "$O" x; ./cutter 5 "$O" x; ./cutter -1 "$O" x
