# Build

`bash source/build.sh` on Ubuntu 24.04 with `python3`, numpy and Pillow, and with
[v810-gcc](https://github.com/jbrandwood/v810-gcc) (commit 7d37f0e, GCC 4.9.4 and binutils 2.27) in the PATH. It writes the disc and
the start ROM into this folder. `bash source/build.sh OUTDIR -DPART=2` repeats one scene (0 to 3) without an end, for measuring.
