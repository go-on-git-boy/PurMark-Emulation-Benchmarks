#!/bin/bash
# build.sh OUT.b : makes the program. Needs only Python 3
set -e
O=$(realpath -m "$1"); cd "$(dirname "$0")"
python3 build.py "$O"
