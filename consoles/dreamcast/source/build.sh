#!/bin/bash
# build.sh [FOLDER] [-DPART=n] : needs gcc-sh4-linux-gnu, binutils-sh4-linux-gnu and python3. PART=0 to 3 repeats one scene without end
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); O=$(realpath -m "${1:-../Dreamcast Benchmark}"); [ $# = 0 ] || shift
sh4-linux-gnu-gcc -ml -m4 -O2 -ffreestanding -nostdlib -static -fno-pic -no-pie -fno-builtin -ffast-math -ffp-contract=off -w -Wl,-T,l.ld -Wl,--build-id=none -Wl,--no-warn-rwx-segments "$@" benchmark.c -o "$T/benchmark.elf" -lgcc
sh4-linux-gnu-objcopy -O binary "$T/benchmark.elf" "$T/benchmark.bin"
python3 disc.py "$O" "$T/benchmark.bin" 1/1
rm -r "$T"
