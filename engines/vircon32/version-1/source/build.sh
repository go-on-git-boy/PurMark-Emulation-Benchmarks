#!/bin/bash
# build.sh OUTPUT : needs python3 with numpy and Pillow, and the Vircon32 tools of github.com/vircon32/ComputerSoftware
# (folder DevelopmentTools, built with cmake; needs libsdl2-dev, libpng-dev). VT = the folder with compile, assemble, packrom, png2vircon, wav2vircon
set -e
S=$(cd "$(dirname "$0")"; pwd); O=$(realpath -m "${1:-$S/Vircon32 Benchmark.v32}"); VT=${VT:-$HOME/w/src/vircon-tools/DevelopmentTools/b}; VI=${VI:-$VT/../Data/include}; W=$(mktemp -d); trap 'rm -rf $W' EXIT
python3 "$S/gen.py" $W; cp "$S/game.c" $W/; cp $VI/{video,audio,time,math}.h $W/; cd $W
for i in 0 1 2 3 4 5 6 7; do $VT/png2vircon t$i.png -o t$i.vtex >/dev/null; T="$T<texture path=\"t$i.vtex\"/>"; done
for i in 0 1 2 3 4 5 6 7 8; do $VT/wav2vircon s$i.wav -o s$i.vsnd >/dev/null; A="$A<sound path=\"s$i.vsnd\"/>"; done
$VT/compile game.c -o game.asm; $VT/assemble game.asm -o game.vbin
echo "<?xml version=\"1.0\" encoding=\"UTF-8\"?><rom-definition version=\"1.0\"><rom type=\"cartridge\" title=\"Vircon32 Benchmark\" version=\"1.0\"/><binary path=\"game.vbin\"/><textures>$T</textures><sounds>$A</sounds></rom-definition>" > game.xml
$VT/packrom game.xml -o game.v32; cp game.v32 "$O"
