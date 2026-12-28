# Build

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh sv "Supervision Benchmark.sv"` on Ubuntu 24.04 with `python3` and Pillow 13.0.0. `LLVM_MOS` has to be the folder of the
llvm-mos compiler (commit a40207a3 was used). With another version of the compiler the file can come out a little different.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.
