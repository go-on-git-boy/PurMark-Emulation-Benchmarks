# Build

`bash source/build.sh neocd "Neo Geo CD Benchmark.cue"` on Ubuntu 24.04 with `gcc-m68k-linux-gnu` (13.3), `sdcc` (4.2), `python3` and Pillow 13.0.0. This gives exactly the files in the download.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.
