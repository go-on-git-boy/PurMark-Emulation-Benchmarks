# Build

`bash source/build.sh OUTDIR` on Ubuntu 24.04 with the packages `gcc-mipsel-linux-gnu` (12), `python3`, `python3-numpy` and Pillow. This gives exactly
the three files in the zip. `-DPART=2` repeats one scene (0 to 3) without an end, for measuring, and `-DHARD=200` puts more in every scene.
