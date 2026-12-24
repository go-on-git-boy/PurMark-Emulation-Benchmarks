#!/bin/bash
# build.sh OUT.bin : needs python3 only
O=$(realpath -m "$1"); cd "$(dirname "$0")" && python3 build.py "$O"
