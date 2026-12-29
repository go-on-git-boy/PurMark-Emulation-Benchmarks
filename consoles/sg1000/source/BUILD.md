# Build

`bash source/build.sh "SG-1000 Benchmark.sg"` on Ubuntu 24.04 with sdcc (4.2), python3, numpy and Pillow. It packs the ready drawings that come with the source (`tms/film.pkl`, `tms/pages.npz`) and gives exactly the file above.

To draw them again: `bash render/b.sh` makes the drawing tool from the Dreamcast version in this repository, then in `tms`: `mkdir -p /tmp/v`, `python3 target.py` and `python3 enc.py`. On another processor the pictures can come out a little differently. `tms/relabel.py` wrote the words on the two still pages.
