# Build

`LLVM_MOS=/path/to/llvm-mos bash source/build.sh "SNES Benchmark.sfc"` on Ubuntu 24.04 with `gcc`, `python3`, `python3-numpy` and `python3-pil`.
`LLVM_MOS` has to be the folder of the llvm-mos compiler, from a release of the llvm-mos SDK (used: clang 24.0.0git, commit 5421e27). This gives exactly the file above.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.
