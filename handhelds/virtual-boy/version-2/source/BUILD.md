# Build

`V810=/path/to/v810- bash source/build.sh vb "Virtual Boy Benchmark.vb"` on Ubuntu 24.04 with `python3` and Pillow 13.0.0. `V810` has to be the path of
[v810-gcc](https://github.com/jbrandwood/v810-gcc) 4.9.4 up to `v810-`.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring. Another version of Pillow can draw the pictures a little differently.
