# Build

`FAST=1 bash source/build.sh OUTDIR` on Ubuntu 24.04 with `gcc`, `gcc-m68k-linux-gnu` (13), `python3`, `python3-numpy`, `python3-pil` and `ffmpeg`. This gives the three files in the zip.
Without `FAST=1` it draws all pictures anew. Add `-DPART=2` to repeat one scene (0 to 3), for measuring.
