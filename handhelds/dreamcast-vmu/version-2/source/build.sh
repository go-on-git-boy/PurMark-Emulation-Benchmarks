#!/bin/bash
# build.sh OUT.vms [CHECK] [ONLY] : needs python3 only; the compiler (mini.py) and the assembler (asm.py, lc86k.py) are here
O=$(realpath -m "$1"); cd "$(dirname "$0")"; [ -f common.py ] || cd ..; python3 vmu.py "$O" ${@:2} && rm -f "$O.sym"
