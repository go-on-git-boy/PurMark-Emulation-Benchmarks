#!/bin/bash
# build.sh [OUT.j64] [-DPART=n] : needs gcc-m68k-linux-gnu, binutils-m68k-linux-gnu and python3. PART=0 to 3 repeats one scene without end
set -e
cd "$(dirname "$0")"; O=${1:-../Jaguar Benchmark.j64}; shift || true; case "$O" in /*) ;; *) O="$PWD/$O";; esac
T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 letters.py > font.h; python3 gen.py assets.bin assets.h; python3 jrisc.py gpu.s gpu.h gpu_code; python3 jrisc.py dsp.s dsp.h dsp_code
m68k-linux-gnu-gcc -m68000 -O2 -std=gnu11 -Wall -Wno-misleading-indentation -ffreestanding -nostdlib -fomit-frame-pointer -fno-pic -no-pie -Wl,--build-id=none -T jag.ld boot.S stage.c "$@" -o jag.elf
m68k-linux-gnu-objcopy -O binary -j .head -j .text -j .rodata -j .assets --pad-to=0x900000 --gap-fill=0xff jag.elf "$O"
[ -n "$ELF" ] && cp jag.elf "$ELF"; m68k-linux-gnu-size jag.elf; ls -l "$O"; cd /; rm -r "$T"
