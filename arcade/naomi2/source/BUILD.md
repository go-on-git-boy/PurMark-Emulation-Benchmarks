# Build

`bash ../../consoles/dreamcast/source/build.sh OUTFOLDER naomi2` on Ubuntu 24.04 with gcc-sh4-linux-gnu, binutils-sh4-linux-gnu, gcc-arm-none-eabi and python3. This gives exactly the two game files of the download.

It is the Dreamcast version's own code. The one difference (`-DELAN`): on this board what goes to the picture chip goes through the geometry chip, so each picture is written as a list into that chip's memory and run with one command. The geometry chip passes it on and calculates none of the points itself.
