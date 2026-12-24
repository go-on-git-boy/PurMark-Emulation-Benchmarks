#!/bin/bash
# build.sh DIR : MacII.ROM, an own one, only good for starting a disk in the Mini vMac emulator
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); mkdir -p "$O"; T=$(mktemp -d); m68k-linux-gnu-as -m68000 rom.s -o $T/r.o; m68k-linux-gnu-objcopy -O binary $T/r.o "$O/MacII.ROM"; rm -r $T
