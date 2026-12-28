# Build

On Ubuntu 24.04 with the packages `cc65` (2.19), `python3` and `python3-pil`. This gives exactly the two files above.

- C64: `bash source/build.sh "C64 Benchmark.prg" 64`
- C128: `bash source/build.sh "C128 Benchmark.prg" 128`

`-DPART=2` behind it repeats one scene (0 to 3) without an end, for measuring.
