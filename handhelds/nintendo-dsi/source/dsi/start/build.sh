#!/bin/bash
# build.sh MELONDS_SOURCE OUT_FOLDER : the start files; needs gcc-arm-none-eabi, python3 with the package cryptography, and the source of melonDS
set -e; S=$(realpath "$1"); O=$(realpath -m "$2"); B=$(mktemp -d); cd "$(dirname "$0")"; for k in 1 0; do arm-none-eabi-as -march=armv5te --defsym BIG=$k bios.s -o $B/$k.o; arm-none-eabi-objcopy -O binary $B/$k.o $B/$k.bin; done; python3 mkstart.py "$S" "$O" $B/1.bin $B/0.bin; rm -r $B
