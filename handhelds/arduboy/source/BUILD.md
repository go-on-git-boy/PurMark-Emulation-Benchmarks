# Build

`bash source/build.sh` on Ubuntu 24.04 with the packages `gcc-avr` (7.3.0), `binutils-avr` (2.26), `avr-libc` (2.0.0) and
`python3`. This gives exactly the game in the download. `bash source/build.sh test.hex -DPART=2` repeats one scene (0 to 3)
without an end, for measuring.
