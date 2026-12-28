#!/bin/bash
# build.sh OUT.dol [-D..] : builds the Wii Benchmark.
# Uses devkitPro if it is installed (DEVKITPRO set or /opt/devkitpro), else its Docker image devkitpro/devkitppc.
# -DPART=0 to 3 repeats one scene without an end, for measuring.
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Wii Benchmark.dol}"); shift || true
export DEVKITPRO=${DEVKITPRO:-/opt/devkitpro}
if [ ! -d "$DEVKITPRO" ]; then exec docker run --rm -v "$PWD:/source:ro" -v "$(dirname "$O"):/output" devkitpro/devkitppc bash /source/build.sh "/output/$(basename "$O")" "$@"; fi
export DEVKITPPC=$DEVKITPRO/devkitPPC PATH=$PATH:$DEVKITPRO/devkitPPC/bin:$DEVKITPRO/devkitA64/bin:$DEVKITPRO/tools/bin; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
powerpc-eabi-gcc -DGEKKO -mrvl -mcpu=750 -meabi -mhard-float -O2 -ffast-math -ffp-contract=off -fwrapv -w -DD=2  -DSAME='"99240E83"' "$@" -I"$DEVKITPRO/libogc/include" sim.c art.c scene.c snd.c r_gx.c -L"$DEVKITPRO/libogc/lib/wii" -logc -lm -o "$T/game.elf"
sed -i "s|/home/[a-z]\{5\}/projects/|/library/sourcefiles/|g" "$T/game.elf" # the C library carries its maker's folder name
elf2dol "$T/game.elf" "$O"
