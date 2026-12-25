#!/bin/bash
# build.sh [OUT.iso] [-DPART=n] : needs gcc-mipsel-linux-gnu, binutils-mipsel-linux-gnu, gcc, ffmpeg, python3 with numpy and Pillow. PART=0 to 3 repeats one scene without end. ART=folder keeps pictures, models and music for the next build
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); O=$(realpath -m "${1:-../PSP Benchmark.iso}"); [ $# = 0 ] || shift; A="${ART:-$T/art}"
[ -f "$A/data.bin" ] || { mkdir -p "$A"; gcc -O2 -w host/tex.c -o "$A/tex" -lm; "$A/tex" "$A"; python3 assets.py "$A" music.wav; }
printf '.section .rodata\n.balign 64\n.globl data\ndata: .incbin "%s/data.bin"\n' "$A" > "$T/data.s"
mipsel-linux-gnu-gcc -march=mips2 -mno-check-zero-division -mabi=eabi -mgp32 -mlong32 -msingle-float -mfp32 -mno-abicalls -fno-pic -G0 -O2 -ffast-math -ffp-contract=off -fsingle-precision-constant -I"$A" -I. \
  -fno-builtin -ffreestanding -fno-toplevel-reorder -nostdlib -static -Wl,--build-id=none -Wl,-z,max-page-size=0x1000 -w -Wa,--no-warn "$@" -T n.ld main.c "$T/data.s" -o "$T/benchmark.elf"
# the system finds the program's description through the address field of the first segment
python3 - "$T/benchmark.elf" <<'P'
import struct,sys
b=bytearray(open(sys.argv[1],'rb').read()); ph=struct.unpack_from('<I',b,28)[0]; i=b.find(b'\0\0\1\1PSP Benchmark'); struct.pack_into('<I',b,ph+12,i); open(sys.argv[1],'wb').write(b)
P
python3 iso.py "$T/benchmark.elf" "$O" "PSP Benchmark" BNCH00001; [ -z "$KEEP" ] || cp "$T/benchmark.elf" "$KEEP"
rm -r "$T"
