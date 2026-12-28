# Build

`bash source/build.sh OUT.z64` on Ubuntu 24.04 with `gcc`, `gcc-mips-linux-gnu` (12.4.0), `binutils-mips-linux-gnu`, `ffmpeg` and `python3`. This gives exactly the file above.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. To make it harder, change only `source/load.h`.
