#!/bin/bash
# build.sh OUT.zip : needs python3 only
O=$(realpath -m "$1"); cd "$(dirname "$0")" && python3 pc1500.py "$O" C27C9768
