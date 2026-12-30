#!/bin/bash
# build.sh OUT.bin : needs python3 and numpy; writes own-g7400.bin, our own start program, beside it
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")"; PYTHONDONTWRITEBYTECODE=1 python3 build.py "$O"
python3 -I - "$(dirname "$O")" <<'P'
import sys
b=bytearray(1024); b[0:2]=bytes([0x84,0]); b[3:5]=bytes([0x84,2]); b[7:9]=bytes([0x84,4]); open(sys.argv[1]+"/own-g7400.bin","wb").write(b) # hands the start and the interrupts on to the cartridge
P
