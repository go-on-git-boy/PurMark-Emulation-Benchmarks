#!/bin/bash
# Build diagnostic-only DOLs. Not part of the PurMark score.
# Needs the same toolchain as build.sh.
set -e
cd "$(dirname "$0")"
OUTDIR=${1:-../diagnostic-dol}
mkdir -p "$OUTDIR"
OUTDIR=$(cd "$OUTDIR" && pwd)
export DEVKITPRO=${DEVKITPRO:-/opt/devkitpro}
export DEVKITPPC=$DEVKITPRO/devkitPPC
export PATH=$PATH:$DEVKITPRO/devkitPPC/bin:$DEVKITPRO/tools/bin
CFLAGS="-DGEKKO -mogc -mcpu=750 -meabi -mhard-float -O2 -ffp-contract=off -fsingle-precision-constant -fno-strict-aliasing -fwrapv -w -I$DEVKITPRO/libogc/include -Idiag"
LDFLAGS="-L$DEVKITPRO/libogc/lib/cube -logc -lm"
for name in cpu_jit fp jit_dispatch fifo gpu_fill tex_copy audio thread_sync; do
	T=$(mktemp -d)
	powerpc-eabi-gcc $CFLAGS "diag/${name}.c" $LDFLAGS -o "$T/game.elf"
	elf2dol "$T/game.elf" "$OUTDIR/${name}.dol"
	rm -rf "$T"
	echo "$OUTDIR/${name}.dol"
done
