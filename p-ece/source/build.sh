#!/bin/bash
# build.sh OUT.pfi [CHECK] [ONLY] : needs python3 with numpy and Pillow; the compiler (mini.py) and the assembler (asm.py, s1c33.py) are here
O=$(realpath -m "$1"); cd "$(dirname "$0")"; [ -f piece.py ] || cd ..; python3 piece.py "$O" ${@:2}
