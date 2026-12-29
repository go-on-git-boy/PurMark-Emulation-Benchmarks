#!/bin/bash
# build.sh OUT.pfi : needs python3 with numpy and Pillow; the show's places are in tools/show
O=$(realpath -m "$1"); cd "$(dirname "$0")" && python3 build.py "$O"
