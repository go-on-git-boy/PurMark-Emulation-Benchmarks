#!/bin/bash
# build.sh OUT.hex [-DPART=n]
set -e
cd "$(dirname "$0")"; O=${1:-../Arduboy Benchmark.hex}; shift || true; case "$O" in /*) ;; *) O="$PWD/$O";; esac
T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 gen.py > assets.h
avr-gcc -mmcu=atmega32u4 -DF_CPU=16000000UL -O2 -std=gnu11 -Wall -Wno-misleading-indentation -ffunction-sections -Wl,--gc-sections game.c "$@" -o game.elf
avr-objcopy -O ihex -j .text -j .data game.elf "$O"; avr-size game.elf; ls -l "$O"; cd /; rm -r "$T"
