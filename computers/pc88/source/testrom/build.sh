#!/bin/bash
# build.sh DIR : n88.rom and disk.rom, own ones, only good for starting a disc in an emulator
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); mkdir -p "$O"; T=$(mktemp -d); cp ../io.inc "$T"/; mkdir "$T/t"; cp *.s "$T/t"; cd "$T/t"
for i in "main n88.rom 32768" "sub disk.rom 2048"; do set -- $i; sdasz80 -o $1.rel $1.s; sdldz80 -i $1.ihx $1.rel; python3 - $1.ihx "$O/$2" $3 <<'P'
import sys
b=bytearray(int(sys.argv[3]))
for l in open(sys.argv[1]):
    n=int(l[1:3],16); a=int(l[3:7],16)
    if l[7:9]=="00": b[a:a+n]=bytes.fromhex(l[9:9+2*n])
open(sys.argv[2],"wb").write(b)
P
done; rm -r "$T"
