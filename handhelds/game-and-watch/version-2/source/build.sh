#!/bin/bash
# build.sh OUT.mgw [CHECK] [ONLY] : needs python3 with numpy and Pillow 13.0.0. ONLY 0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")" && python3 gen.py "$(cd "$OLDPWD"; realpath -m "$1")" "${@:2}"
