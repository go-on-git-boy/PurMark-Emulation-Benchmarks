# Build

`BOOT=scv.zip bash source/build.sh "Super Cassette Vision Benchmark.bin"` with python3 and numpy. It writes the `.cart` file too, and gives exactly the files in the download.

The drawings are ready in `show.pkl`. To make them again: `bash render/b.sh` in `consoles/sg1000/source` makes the drawing tool from the Dreamcast version, then `python3 scenes.py` here (numpy and Pillow) writes `show.pkl`. On another processor they can come out a little differently, and then the check number changes.
