#!/bin/bash
# build.sh [FOLDER] : builds the disc and the start ROM into FOLDER (standard: the folder above). Needs gcc-m68k-linux-gnu, genisoimage, python3 with numpy and Pillow
set -e; F=$(realpath -m "${1:-$(dirname "$0")/..}"); W=$(mktemp -d); trap 'rm -rf $W' EXIT; cp "$(dirname "$0")"/* $W/; cd $W; mkdir -p o "$F/cd32"
python3 gen.py o/a; bash mkrom.sh; bash prog.sh o/BENCH; python3 disc.py o/BENCH o/a/tune.pcm "$F/Amiga CD32 Benchmark"; cp o/kick40060.CD32 "$F/cd32/"
