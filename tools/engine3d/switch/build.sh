#!/bin/bash
# build.sh OUT.nro [-D..] : builds the Switch Benchmark from the files here.
# Uses devkitPro if it is installed (DEVKITPRO set or /opt/devkitpro), else its Docker image devkitpro/devkita64.
# -DPART=0 to 3 repeats one scene without an end, for measuring. -DDUMP writes every picture and its sound to the memory card, for a video.
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); shift
export DEVKITPRO=${DEVKITPRO:-/opt/devkitpro}
if [ ! -d "$DEVKITPRO" ]; then exec docker run --rm -v "$PWD:/source:ro" -v "$(dirname "$O"):/output" devkitpro/devkita64 bash /source/build.sh "/output/$(basename "$O")" "$@"; fi
export PATH=$PATH:$DEVKITPRO/devkitA64/bin:$DEVKITPRO/tools/bin; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; P=$DEVKITPRO/portlibs/switch
A="-march=armv8-a+crc+crypto -mtune=cortex-a57 -mtp=soft -fPIE -D__SWITCH__ -O2 -ffp-contract=off -fsingle-precision-constant -fno-strict-aliasing -fwrapv -fsigned-char -w"
aarch64-none-elf-gcc -c $A "$@" -I"$DEVKITPRO/libnx/include" -I"$P/include" main.c -o "$T/main.o"
aarch64-none-elf-gcc -c $A "$@" -I"$DEVKITPRO/libnx/include" -I"$P/include" plat.c -o "$T/plat.o"
aarch64-none-elf-gcc $A "$T/main.o" "$T/plat.o" -specs="$DEVKITPRO/libnx/switch.specs" -L"$P/lib" -L"$DEVKITPRO/libnx/lib" -lglad -lEGL -lglapi -ldrm_nouveau -lnx -lstdc++ -lm -s -Wl,--build-id=none -o "$T/game.elf"
sed -i "s|/home/[a-z]\{5\}/projects/|/library/sourcefiles/|g" "$T/game.elf" # the C library carries its maker's folder name
nacptool --create "Switch Benchmark" "Freeware, never to be sold" "2.0.0" "$T/game.nacp"
elf2nro "$T/game.elf" "$O" --nacp="$T/game.nacp"
