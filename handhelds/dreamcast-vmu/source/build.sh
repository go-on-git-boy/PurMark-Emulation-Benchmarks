#!/bin/bash
# build.sh OUT.vms : needs python3 with numpy; the assembler (asm.py, lc86k.py) is here, the show comes from tools/show of this repository
O=$(realpath -m "$1"); cd "$(dirname "$0")"; python3 build.py "$O"
