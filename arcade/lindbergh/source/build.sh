#!/bin/bash
# build.sh [OUT.elf] [-D..] : builds the Lindbergh Benchmark, a 32-bit Linux program.
# Needs on Ubuntu 24.04: gcc-multilib, and after "dpkg --add-architecture i386" libgl-dev:i386 libx11-dev:i386 and libxext-dev:i386.
# -DPART=0 to 3 repeats one scene without an end, for measuring; -DSKIP=45 draws only every 45th picture but calculates all.
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../roms/lindbergh-benchmark.elf}"); shift || true; mkdir -p "$(dirname "$O")"; cp linuxloader.ini "$(dirname "$O")"/
gcc -m32 -march=pentium4 -mfpmath=sse -O2 -fwrapv -w -fno-stack-protector -fno-pie -no-pie -U_FORTIFY_SOURCE -DD=3 -DSAME='"BD92CB59"' "$@" sim.c art.c scene.c snd.c r_gl2.c plat_lindbergh.c -o "$O" -Wl,--build-id=none -Wl,--hash-style=both -s -Wl,--no-as-needed -lGL -lX11 -lXext -lm -lpthread -ldl
