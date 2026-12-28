#!/bin/bash
# build.sh OUT.mgw [CHECK] : needs gcc, ffmpeg and python3 with numpy. About 2 GB of memory
cd "$(dirname "$0")" && python3 gen.py "$(cd "$OLDPWD"; realpath -m "$1")" "${@:2}"
