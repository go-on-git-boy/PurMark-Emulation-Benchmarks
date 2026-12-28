# Build

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh lynx "Atari Lynx Benchmark.lnx"` on Ubuntu 24.04 with the packages `cc65` (2.19) and `python3`, and Pillow 13.0.0. `LLVM_MOS` has to be
the folder of the llvm-mos compiler. With another version of it the file can come out a little different.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.
