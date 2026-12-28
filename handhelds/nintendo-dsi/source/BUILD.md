# Build

`bash source/dsi/build.sh "DSi Benchmark.nds"` on Ubuntu 24.04 with gcc-arm-none-eabi (13.2.1) and python3. `source/dsi/start/` makes the start files. It needs the Python package cryptography and the source of melonDS, from which it reads how the storage is scrambled. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.
