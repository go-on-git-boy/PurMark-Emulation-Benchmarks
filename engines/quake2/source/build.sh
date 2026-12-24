#!/bin/bash
# build.sh OUTDIR : makes OUTDIR/baseq2/pak0.pak. Ubuntu 24.04: python3 python3-numpy; ERICW=folder with qbsp, vis, light (ericw-tools 2.0.0-alpha9)
set -e; H=$(cd "$(dirname "$0")"; pwd); W=${WORK:-$(mktemp -d)}; mkdir -p "$1/baseq2" "$W"; O=$(realpath "$1"); python3 "$H/gen.py" "$W"
one() { cd "$W/maps"; { "$ERICW/qbsp" -q2bsp -nocolor -noprogress -threads 1 -path "$W" $1.map && { [ $1 = flight ] || "$ERICW/vis" -nocolor -noprogress -threads 1 $([ $1 = battle ] || echo -fast) $1.bsp; } && "$ERICW/light" -bounce 0 -nocolor -noprogress -threads 1 $1.bsp; } > $1.txt 2>&1 || { tail -5 $1.txt; return 1; }; }
export -f one; export W ERICW; echo flight race crowd battle title | tr ' ' '\n' | xargs -P4 -I{} bash -c 'one {}'
python3 "$H/pak.py" "$W" "$O/baseq2/pak0.pak"
