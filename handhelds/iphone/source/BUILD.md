# Build

`LD=arm-apple-darwin11-ld NM=arm-apple-darwin11-nm bash source/iphone/build.sh "iPhone Benchmark.ipa"` on Ubuntu 24.04 with clang 18, python3, and the linker and `nm` of the free [cctools-port](https://github.com/tpoechtrager/cctools-port). We used cctools-port as of 2026-12-24 (commit `7c795a0`). Built on a second computer, the program came out the same except for the order of its list of names. Apple's development kit isn't needed.
