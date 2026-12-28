# Build

`PALETTE=/path/to/Palette.c LLVM_MOS=/path/to/llvm-mos bash source/a78/all.sh "Atari 7800 Benchmark.a78"` on Ubuntu 24.04 with `gcc`, `python3`, `python3-numpy`, `python3-scipy` and `python3-pil`, in about 4 minutes.
`LLVM_MOS` has to be the folder of the llvm-mos compiler, from a release of the llvm-mos SDK (commit 5421e27). `PALETTE` is the file `core/Palette.c` of [ProSystem](https://github.com/libretro/prosystem-libretro). Only its list of colors is read.
The pictures are calculated anew, and that depends on the processor. On our second computer the file differed in 5 of its 524,416 bytes.
