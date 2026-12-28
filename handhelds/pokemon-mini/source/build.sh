#!/bin/bash
# build.sh OUT.min : needs python3 with numpy; the show's places and tune are in tools/show
O=$(realpath -m "$1"); cd "$(dirname "$0")" && python3 build.py "$O"
