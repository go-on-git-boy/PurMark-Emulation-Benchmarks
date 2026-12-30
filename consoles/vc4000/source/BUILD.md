# Build

`bash source/build.sh "Interton VC 4000 Benchmark.bin"` with python3 and numpy gives exactly the file of the download. The assembler (`asm.py`, `s2650.py`) was made for these games too.

The drawings are ready in `film.pkl` and `pages.pkl`. To make them again: `bash render/b.sh` in `consoles/sg1000/source` makes the drawing tool from the Dreamcast version, then run `python3 film.py` and `python3 pic.py` here with `RENDER` set to that folder (numpy, scipy and Pillow). On another processor they can come out a little differently, and then the check number changes.
