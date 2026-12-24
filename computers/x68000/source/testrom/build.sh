#!/bin/bash
# build.sh DIR : iplrom.dat and an empty cgrom.dat, own ones, only good for starting a disk in an emulator
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); mkdir -p "$O"; T=$(mktemp -d); m68k-linux-gnu-as -m68000 rom.s -o $T/r.o; m68k-linux-gnu-objcopy -O binary $T/r.o "$O/iplrom.dat"; head -c 786432 /dev/zero > "$O/cgrom.dat"; rm -r $T
