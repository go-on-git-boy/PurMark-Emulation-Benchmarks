#!/bin/bash
# build.sh OUTFOLDER : makes samnmax.000 and samnmax.001. Ubuntu 24.04 with python3, numpy, git, make, gcc, bison, libfreetype-dev
# SCUMMC=folder of a built ScummC (https://github.com/jamesu/scummc); without it, it is fetched and built
set -e; O=$(realpath -m "$1"); H=$(cd "$(dirname "$0")"; pwd); T=$(mktemp -d); trap 'rm -rf $T' EXIT; mkdir -p "$O"
if [ -z "$SCUMMC" ]; then SCUMMC=$T/scummc; git clone -q https://github.com/jamesu/scummc.git $SCUMMC; (cd $SCUMMC; git checkout -q 449fd28186d642de7bb22a8e73f9226a7a7fa5ea; ./configure; make) > $T/log 2>&1; fi
B=$(dirname "$(ls $SCUMMC/build*/*/scc)"); P=$T/p; python3 "$H/gen.py" $P; cd $P
for c in *.scost; do $B/cost -o ${c%.scost}.cost -I . $c; done
for v in *.voc; do $B/soun -o ${v%.voc}.soun -voc $v; done
$B/soun -o tune.soun -adl tune.mid -rol tune.mid -gmd tune.mid
$B/scc -o bench.roobj -V 6 -I $SCUMMC/include -I . -R . bench.scc; $B/sld -o samnmax -key 0x69 bench.roobj
# ScummC writes wrong numbers for the three colour cycles of RACE: put 3, 2, 1 there
python3 - <<'X'
d=bytearray(x^0x69 for x in open('samnmax.001','rb').read()); i=d.index(b'CYCL\0\0\0\x24')+8
for k in range(3): d[i+9*k]=3-k
open('samnmax.001','wb').write(bytes(x^0x69 for x in d))
X
cp samnmax.000 samnmax.001 "$O/"; ls -l "$O"
