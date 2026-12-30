#!/bin/bash
# build_vircon32.sh OUT.v32 : from the files beside it (make_vircon32.py wrote data.h, data.bin, the textures t*.png and the sounds s*.flac). Needs ffmpeg for the sounds.
# Needs the Vircon32 tools of github.com/vircon32/ComputerSoftware (folder DevelopmentTools, built with cmake); VT = the folder with compile, assemble, packrom, png2vircon, wav2vircon
set -e
O=$(realpath -m "$1"); S=$(pwd); VT=${VT:-$HOME/w/vt}; VI=${VI:-$HOME/vircon32/computersoftware/DevelopmentTools/Data/include}; W=$(mktemp -d); trap 'rm -rf $W' EXIT
cp console_vircon32.c data.h data.bin $W/; cp $VI/{video,audio,time}.h $W/; cd $W
T=; A=
for f in $S/t*.png; do n=$(basename $f .png); $VT/png2vircon $f -o $n.vtex >/dev/null; T="$T<texture path=\"$n.vtex\"/>"; done
for i in 0 1 2 3 4 5; do ffmpeg -v error -i $S/s$i.flac -c:a pcm_s16le -map_metadata -1 -fflags +bitexact s$i.wav; $VT/wav2vircon s$i.wav -o s$i.vsnd >/dev/null; A="$A<sound path=\"s$i.vsnd\"/>"; done
$VT/compile console_vircon32.c -o game.asm; $VT/assemble game.asm -o game.vbin
echo "<?xml version=\"1.0\" encoding=\"UTF-8\"?><rom-definition version=\"1.0\"><rom type=\"cartridge\" title=\"Vircon32 Benchmark\" version=\"2.0\"/><binary path=\"game.vbin\"/><textures>$T</textures><sounds>$A</sounds></rom-definition>" > game.xml
$VT/packrom game.xml -o game.v32 >/dev/null; cp game.v32 "$O"
ls -l "$O"
