#!/bin/bash
# build.sh OUTPUT.sg : packs the ready drawings, the song and the program
set -e; O=$(realpath -m "$1"); cd "$(dirname "$0")/tms"; EXPECT=0x79F81EA7 python3 pack.py "$O"
