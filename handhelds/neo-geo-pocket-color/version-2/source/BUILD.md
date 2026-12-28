# Build

`bash source/build.sh ngpc "Neo Geo Pocket Color Benchmark.ngc"` on Ubuntu 24.04 with the packages `sdcc` (4.2) and `python3`, and Pillow 13.0.0. This gives exactly the file above.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.
