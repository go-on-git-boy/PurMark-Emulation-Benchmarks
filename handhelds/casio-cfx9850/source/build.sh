#!/bin/bash
# build.sh OUT.zip : needs python3 only
O=$(realpath -m "$1"); cd "$(dirname "$0")" && python3 casio.py "$O" D51C5983
