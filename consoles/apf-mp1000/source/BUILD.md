# Build

`BOOT=apfm1000.zip bash source/build.sh "APF MP1000 Benchmark.bin"` with Python 3, numpy and scipy gives exactly the files of the download. The translator for the console's processor (6800) is our own. `play.s` is the program.

The pictures are ready in `film.pkl`. To make them again: `bash render/b.sh` in `consoles/sg1000/source` makes the drawing tool from the Dreamcast version, then run `python3 film.py` with `RENDER` set to that folder, and `python3 pic.py` (numpy, scipy and Pillow). On another processor they can come out a little differently, and then the check number changes.
