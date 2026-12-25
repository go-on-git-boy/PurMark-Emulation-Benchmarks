#!/bin/bash
# build.sh OUT.bin [NAME=VALUE ..] : the program, and mk14vdu.zip beside it
set -e
d=$(cd "$(dirname "$0")"; pwd); o=$(realpath -m "$1"); shift; mkdir -p "$(dirname "$o")"; t=$(mktemp -d)
python3 -B "$d/asm.py" "$d/game.asm" $t/rom "$o" "$@"; python3 -B "$d/make.py" $t/rom "$(dirname "$o")/mk14vdu.zip"; rm -r $t
