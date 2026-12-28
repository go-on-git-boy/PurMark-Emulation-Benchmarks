# Build

`bash source/build.sh "3DO Benchmark.iso"` on Ubuntu 24.04 with python3, numpy, Pillow and curl. This gives exactly the file above. The console's
processor is too old for today's compilers, so `source/tools.sh` fetches GCC 6.3.1 and binutils 2.27 (GPL) and the library isl 0.17.1 (MIT)
into a folder of its own. Nothing of them is in the game.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.
