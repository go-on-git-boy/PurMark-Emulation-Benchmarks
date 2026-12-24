#!/bin/bash
# build.sh OUT.min [CHECK] [ONLY] : needs python3 only; the compiler (mini.py) and the assembler (asm.py, s1c88.py) are here
O=$(realpath -m "$1"); cd "$(dirname "$0")"; [ -f common.py ] || cd ..; python3 pm.py "$O" ${@:2} && rm -f "$O.sym"
