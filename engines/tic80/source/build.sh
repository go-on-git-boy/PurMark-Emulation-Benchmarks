#!/bin/bash
# build.sh OUTFILE : Ubuntu 24.04 with python3 and numpy
set -e; python3 "$(cd "$(dirname "$0")"; pwd)/gen.py" "$1"; ls -l "$1"
