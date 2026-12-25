#!/bin/bash
# build.sh [OUT.rim] : needs python3 with pycparser, and gcc for its preprocessor
python3 "$(dirname "$0")/make.py" "$(realpath -m "${1:-pdp1-benchmark.rim}")" $2
