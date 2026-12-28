#!/bin/bash
# build.sh OUT.tgc : writes the cartridge and, beside it, gamecom.zip with the start program.
# Needs python3 with numpy and Pillow; the assembler (asm.py, sm8521.py) is here.
O=$(realpath -m "$1"); cd "$(dirname "$0")"; [ -f build.py ] || cd ..; python3 -B build.py "$O" "$(dirname "$O")/gamecom.zip"
