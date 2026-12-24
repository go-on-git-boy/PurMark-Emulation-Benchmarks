#!/bin/bash
# build.sh DIR : palmos41-en-m515.rom, an own one, only good for starting the benchmark in the emulator Mu. It holds nothing of Palm OS
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; mkdir -p "$O"; T=$(mktemp -d); m68k-linux-gnu-as -m68000 --register-prefix-optional rom.s -o $T/r.o; m68k-linux-gnu-ld -Ttext=0 -e 0 -o $T/r.elf $T/r.o; m68k-linux-gnu-objcopy -O binary -j .text $T/r.elf $T/r.bin; head -c 4194304 /dev/zero > "$O/palmos41-en-m515.rom"; dd if=$T/r.bin of="$O/palmos41-en-m515.rom" conv=notrunc status=none; rm -r $T
