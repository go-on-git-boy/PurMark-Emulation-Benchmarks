# Build

`bash source/build.sh "VMU Benchmark.vms"` with python3 and numpy. It reads the show from `tools/show` of this repository.

To check it, `host.c` runs the game in VeMUlator ([source](https://github.com/libretro/vemulator-libretro), commit 27a062f) and writes every picture and the sound to files.
`SYM=name bash source/build.sh ...` also writes the pictures that should appear (name.shown.npy). All 2760 have to be exact, 3 pictures after the start;
if not, change DELAY in build.py.
