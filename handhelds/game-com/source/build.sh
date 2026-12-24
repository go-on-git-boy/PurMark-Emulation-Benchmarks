#!/bin/bash
# build.sh OUT.tgc [CHECK] [ONLY] : writes the cartridge and, beside it, gamecom.zip with the start program.
# Needs python3 with numpy and Pillow; the compiler (mini.py) and the assembler (asm.py, sm8521.py) are here
O=$(realpath -m "$1"); cd "$(dirname "$0")"; [ -f gcom.py ] || cd ..; python3 gcom.py "$O" "$(dirname "$O")/gamecom.zip" ${@:2}
