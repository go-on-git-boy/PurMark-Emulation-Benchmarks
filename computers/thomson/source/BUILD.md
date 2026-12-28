# Build

`bash source/build.sh "Thomson MO5 Benchmark.m5"` on Ubuntu 24.04 with gcc, python3, Pillow 10.2.0, pycparser and [6809tools](https://github.com/8bitworkshop/6809tools) (commit 1ff9f4c, CMOC 0.1.67 and
lwtools). Two builds on the computer where it was made gave the same file. We haven't built it on a second one. Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.
