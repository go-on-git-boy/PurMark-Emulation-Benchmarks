#!/bin/bash
# Build PART=0..3 DOLs. Each repeats one PurMark scene. Not a full scored run.
set -e
cd "$(dirname "$0")"
OUTDIR=${1:-../part-dol}
mkdir -p "$OUTDIR"
OUTDIR=$(cd "$OUTDIR" && pwd)
for p in 0 1 2 3; do
	bash build.sh "$OUTDIR/part-${p}.dol" -DPART=$p
done
