#!/bin/bash
# build.sh OUT.bin : needs python3 only
cd "$(dirname "$0")" && PYTHONDONTWRITEBYTECODE=1 python3 build.py "$(realpath -m "$1")"
