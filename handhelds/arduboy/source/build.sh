#!/bin/bash
# build.sh [OUT.zip or OUT.hex] : needs gcc, gcc-avr, avr-libc and python3 with numpy; the show's places and tune are in tools/show
set -e
S="$(cd "$(dirname "$0")" && pwd)"; G="$S/.."; O=$(realpath -m "${1:-$G/Arduboy Benchmark.zip}"); export SHOWDIR="${SHOWDIR:-$S/../../../tools/show}"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; cp "$S/game.c" "$S/gen.py" "$T"/; cd "$T"
python3 gen.py > assets.h
# the check number the game must reach: the same program, run on this computer
gcc -O2 -w -DHOST game.c -o host; E=$(./host 2>&1 >/dev/null); echo "$E" > "$S/check.txt"
avr-gcc -mmcu=atmega32u4 -DF_CPU=16000000UL -Os -std=gnu11 -ffunction-sections -Wl,--gc-sections -DEXPECT=0x$E $DEFS game.c -o game.elf
avr-objcopy -O ihex -j .text -j .data game.elf game.hex
avr-size game.elf
case "$O" in
*.zip) python3 - "$O" "$G" "$S" <<'PY'
import sys,zipfile
out,g,s=sys.argv[1:]; root=g+"/../../"
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
    for name,path in (("Arduboy Benchmark.hex","game.hex"),("LICENSE.txt",root+"LICENSE"),("BUNDLING.txt",root+"BUNDLING.md"),("avr-libc-LICENSE.txt",g+"/avr-libc-LICENSE.txt")):
        i=zipfile.ZipInfo("Arduboy Benchmark/"+name,(2026,12,28,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16
        z.writestr(i,open(path,"rb").read())
PY
;;
*) cp game.hex "$O";;
esac
