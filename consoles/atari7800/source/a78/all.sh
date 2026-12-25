#!/bin/bash
# all.sh OUT.a78 : from the Dreamcast version's own source to the game (about 3 minutes). Needs llvm-mos (LLVM_MOS=its folder), gcc, python3 with numpy and PIL. PALETTE=core/Palette.c of github.com/libretro/prosystem-libretro, read for the colors only
set -e; D="$(cd "$(dirname "$0")" && pwd)"; O="$(realpath -m "$1")"; bash "$D/../render/b.sh"; cd "$D"; python3 t6.py; LEAD=32 bash build.sh "$O"
