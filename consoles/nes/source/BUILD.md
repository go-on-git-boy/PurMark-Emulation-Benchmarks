# Build

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh "NES Benchmark.nes"` on Ubuntu 24.04 with the packages `python3`, `python3-pil` and `python3-numpy`.
`LLVM_MOS` has to be the folder of the llvm-mos compiler, from the newest release of the llvm-mos SDK (compiler commit 5421e27). With another version the file can come out a little different.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. To make it harder, change only `source/load.h`.
The figures in `source/plain.npz` were drawn by the program of the Dreamcast version, without textures. `source/master/` shows how, it isn't needed for a build.
