#!/bin/bash
# build.sh OUT.bin : needs sdcc (its assembler and linker), python3 and numpy
O=$(realpath -m "$1"); cd "$(dirname "$0")" && PYTHONDONTWRITEBYTECODE=1 python3 build.py "$O"
