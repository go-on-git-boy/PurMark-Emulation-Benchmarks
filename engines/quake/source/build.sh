#!/bin/bash
# build.sh OUTDIR : makes OUTDIR/id1/pak0.pak. Ubuntu 24.04: python3 python3-numpy; GMQCC=path of gmqcc, ERICW=folder with qbsp, vis, light
set -e; H=$(cd "$(dirname "$0")"; pwd); W=${WORK:-$(mktemp -d)}; mkdir -p "$1/id1" "$W"; O=$(realpath "$1"); python3 "$H/gen.py" "$W"
cp "$H"/*.qc "$W"; cd "$W"; "$GMQCC" -std=gmqcc -O2 -fftepp -o progs.dat sys.qc game.qc > qc.log 2>&1 || { grep -v warning qc.log; exit 1; }
one() { cd "$W/maps"; "$ERICW/qbsp" -splitsky -wadpath "$W" $1.map > $1.log 2>&1 || { tail -5 $1.log; return 1; }; "$ERICW/vis" $([ $1 = battle ] && echo -level 2 || echo -fast) -threads 1 $1.bsp >> $1.log 2>&1; "$ERICW/light" -threads 1 ${LIGHT:--extra} $1.bsp >> $1.log 2>&1; }
export -f one; export W ERICW VIS LIGHT; echo title flight race crowd battle result | tr ' ' '\n' | xargs -P4 -I{} bash -c 'one {}'
cp "$W/maps/title.bsp" "$W/maps/start.bsp"   # the level that the engine opens for "Restart" and for a new game
python3 "$H/pak.py" "$W" "$O/id1/pak0.pak"
