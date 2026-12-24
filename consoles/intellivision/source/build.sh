#!/bin/bash
# build.sh OUT.int : needs python3 only
cd "$(dirname "$0")" && PYTHONDONTWRITEBYTECODE=1 python3 build.py "$(realpath -m "$1")"
