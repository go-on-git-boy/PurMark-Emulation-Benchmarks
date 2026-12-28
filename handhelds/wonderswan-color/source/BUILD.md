# Build

`WATCOM=/path/to/watcom bash source/build.sh wsc "WonderSwan Color Benchmark.wsc"` on Ubuntu 24.04 with the packages `nasm` and `python3`, and Pillow 13.0.0. `WATCOM` has to be
the folder of the Open Watcom 2 compiler. With another version of it the file can come out a little different.
Add `-dPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.
