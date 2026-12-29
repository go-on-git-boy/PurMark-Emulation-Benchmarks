#!/bin/bash
# build.sh OUT.bin : needs sdcc 4.2, python3 and numpy. BOOT=astrocde.zip writes the start file too
set -e; O=$(realpath -m "$1"); [ -z "$BOOT" ] || BOOT=$(realpath -m "$BOOT"); cd "$(dirname "$0")"; python3 pack.py "$O"; [ -z "$BOOT" ] || python3 mkstart.py "$BOOT"
