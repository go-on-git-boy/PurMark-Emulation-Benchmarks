#!/bin/bash
# build.sh OUT.nro [-D..] : builds the Switch Benchmark.
# Uses devkitPro if it is installed (DEVKITPRO set or /opt/devkitpro), else its Docker image devkitpro/devkita64.
# -DPART=0 to 3 repeats one scene without an end, for measuring.
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Switch Benchmark.nro}"); shift || true
export DEVKITPRO=${DEVKITPRO:-/opt/devkitpro}
if [ ! -d "$DEVKITPRO" ]; then exec docker run --rm -v "$PWD:/source:ro" -v "$(dirname "$O"):/output" devkitpro/devkita64 bash /source/build.sh "/output/$(basename "$O")" "$@"; fi
export DEVKITPPC=$DEVKITPRO/devkitPPC PATH=$PATH:$DEVKITPRO/devkitPPC/bin:$DEVKITPRO/devkitA64/bin:$DEVKITPRO/tools/bin; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
P=$DEVKITPRO/portlibs/switch
for f in sim art scene snd r_gl plat_switch; do aarch64-none-elf-gcc -c -march=armv8-a+crc+crypto -mtune=cortex-a57 -mtp=soft -fPIE -D__SWITCH__ -O2 -fwrapv -w -DD=4 -DSAME='"E857A7F6"' "$@" -I"$DEVKITPRO/libnx/include" -I"$P/include" $f.c -o "$T/$f.o"; done
aarch64-none-elf-gcc -march=armv8-a+crc+crypto -mtune=cortex-a57 -mtp=soft -fPIE "$T"/{sim,art,scene,snd,r_gl,plat_switch}.o -specs="$DEVKITPRO/libnx/switch.specs" -L"$P/lib" -L"$DEVKITPRO/libnx/lib" -lglad -lEGL -lglapi -ldrm_nouveau -lnx -lstdc++ -lm -s -Wl,--build-id=none -o "$T/game.elf"
F() { sed -i "s|/home/[a-z]\{5\}/projects/|/library/sourcefiles/|g" "$1"; } # the C library carries its maker's folder name
F "$T/game.elf"
nacptool --create "Switch Benchmark" "Freeware, never to be sold" "1.0.0" "$T/game.nacp"
elf2nro "$T/game.elf" "$O" --nacp="$T/game.nacp"
