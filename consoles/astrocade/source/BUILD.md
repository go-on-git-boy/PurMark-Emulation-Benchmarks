# Build

`BOOT=astrocde.zip bash source/build.sh "Bally Astrocade Benchmark.bin"` with sdcc 4.2, python3 and numpy gives exactly the files in the download.

The drawings are ready in `idx.npz`, `zones.pkl` and `pages.pkl`. To make them again: `bash render/b.sh` in `consoles/sg1000/source` makes the drawing tool from the Dreamcast version, then run `STEP=3 python3 film.py`, `python3 zones.py` and `python3 pages.py` here with `RENDER` set to that folder (numpy and Pillow). On another processor they can come out a little differently, and then the check number changes.
