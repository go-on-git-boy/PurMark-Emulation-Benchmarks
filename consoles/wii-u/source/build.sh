#!/bin/bash
# build.sh OUT.rpx [-D..] : builds the Wii U Benchmark.
# Uses devkitPro if it is installed (DEVKITPRO set or /opt/devkitpro), else its Docker image devkitpro/devkitppc.
# -DPART=0 to 3 repeats one scene without an end, for measuring.
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Wii U Benchmark.rpx}"); shift || true
export DEVKITPRO=${DEVKITPRO:-/opt/devkitpro}
if [ ! -d "$DEVKITPRO" ]; then exec docker run --rm -v "$PWD:/source:ro" -v "$(dirname "$O"):/output" devkitpro/devkitppc bash /source/build.sh "/output/$(basename "$O")" "$@"; fi
export DEVKITPPC=$DEVKITPRO/devkitPPC PATH=$PATH:$DEVKITPRO/devkitPPC/bin:$DEVKITPRO/devkitA64/bin:$DEVKITPRO/tools/bin; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
U=$DEVKITPRO/wut
powerpc-eabi-gcc -mcpu=750 -meabi -mhard-float -D__WIIU__ -D__WUT__ -DESPRESSO -O2 -fwrapv -w -DD=3 -DSAME='"BD92CB59"' "$@" -I"$U/include" sim.c art.c scene.c snd.c r_gx2.c -specs="$U/share/wut.specs" -L"$U/lib" -lwut -lm -o "$T/game.elf"
elf2rpl "$T/game.elf" "$O"
wuhbtool "$O" "${O%.rpx}.wuhb" --name "Wii U Benchmark" --short-name "Wii U Benchmark" --author "Freeware, never to be sold" >/dev/null
