#!/bin/bash
# build.sh z OUT.z5 | glulx OUT.gblorb | tads OUT.t3 : needs python3 and Inform 6 (inform6)
set -e; M=$1; O=$(realpath -m "$2"); cd "$(dirname "$0")"; B=${BUILD:-$(mktemp -d)}; mkdir -p "$B"
python3 -B own.py $M "$B"; cp $M.* game.c mus.py blorb.py pics.py art.py letters.py "$B"/; cd "$B"
case $M in
z) inform6 -~S -s -v5 z.inf "$O"; python3 mus.py .; python3 blorb.py "${O%.z5}.zblorb" "$O" .;;
glulx) inform6 -~S -s -G glulx.inf game.ulx; python3 mus.py .; python3 -B pics.py .; python3 blorb.py "$O" game.ulx .;;
tads) cp game.t3 "$O";;
esac
