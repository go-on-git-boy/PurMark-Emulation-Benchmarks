# Build

`bash source/build.sh "Cassette Vision Benchmark.bin777"` with python3, numpy and Pillow. This gives exactly the two files in the download.

The drawings are ready in `drawings.pkl`. To make them again, run `python3 drawings.py` in this folder (it writes `drawings.pkl`). It places the shapes over small pictures of the Dreamcast version (`targets.npz`); `target.py` made those with the drawing tool in `consoles/sg1000/source`.
