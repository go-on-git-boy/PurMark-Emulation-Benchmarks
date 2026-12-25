#!/bin/bash
# build.sh OUT.sgs [check number] [one scene] : needs python3 only
set -e; OUT=$(realpath -m "$1"); cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1
python3 sgs.py 128,128,52,2222,"GVM" "$OUT" ${2:-$(cat check)} $3
