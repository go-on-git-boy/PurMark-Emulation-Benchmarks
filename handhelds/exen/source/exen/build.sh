#!/bin/bash
# build.sh OUT.exn [check number] [one scene] : needs python3 only
set -e; OUT=$(realpath -m "$1"); cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
python3 nexe.py 136,176,72,2222,"EXEN" "$OUT" ${2:-$(cat check)} $3
