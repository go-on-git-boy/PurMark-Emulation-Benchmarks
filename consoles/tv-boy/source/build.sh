#!/bin/bash
# build.sh OUT.zip [ca65 options] : needs cc65 (ca65, ld65), python3
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; B=$(mktemp -d); cp *.* $B/; cd $B
python3 gen.py; printf 'MEMORY { Z: start=0, size=$100; R: file=%%O, start=$F000, size=$1000, fill=yes; } SEGMENTS { CODE: load=R, type=ro; ZEROPAGE: load=Z, type=zp; }\n' > b.cfg
CHECK=${CHECK:-$(cat check.txt)}
for b in 0 1 2 3; do ca65 -D EXPECT=\$$CHECK "$@" -l b$b.lst b$b.s -o b$b.o; ld65 -C b.cfg b$b.o -o b$b.bin; done
[ -z "$LST" ] || cp *.lst $LST/
python3 -I - "$O" <<'Q'
# the console's one chip: 128 banks of 4 KB, ours 32 times. Writing a number to F800 chooses the bank
import sys,zipfile
b=b"".join(open(f"b{i}.bin","rb").read() for i in range(4)); assert len(b)==16384
zipfile.ZipFile(sys.argv[1],"w",zipfile.ZIP_DEFLATED).writestr(zipfile.ZipInfo("ns-31_n_tv-bot_127g-nics.59874.bin",(1980,1,1,0,0,0)),b*32)
Q
cd /; rm -r $B
