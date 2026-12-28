# Build

`FAST=1 bash source/build.sh "Genesis Benchmark.gen"` on Ubuntu 24.04 with `gcc`, `gcc-m68k-linux-gnu` (13), `sdcc` (4.2), `python3`, `python3-numpy` and `python3-pil`. This gives exactly the file above.
Without `FAST=1` it draws all pictures anew. Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.
