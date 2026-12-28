# Build

`bash source/build.sh "32X Benchmark.32x"` on Ubuntu 24.04 with `gcc-sh-elf`, `gcc-m68k-linux-gnu`, `python3`, `python3-numpy` and `python3-pil`. This gives exactly the file in the zip.
It is made from the Dreamcast's files with `tools/pm3 game 32x`. `-DHALF=0` draws every line (slower: then PACE0..3 need new values).
