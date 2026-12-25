#!/bin/bash
# build.sh OUT.sgs [check number] [one scene] : needs python3 only
set -e; OUT=$(realpath -m "$1"); cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
python3 sgs.py 120,148,60,2222,"GNEX" "$OUT" ${2:-$(cat check)} $3
