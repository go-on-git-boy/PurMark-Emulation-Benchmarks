# Build

`bash source/build.sh OUTFOLDER` on Ubuntu 24.04 with `gcc`, `python3`, `python3-numpy`, `python3-scipy` and `python3-pil`. It makes `Mega Duck Benchmark.bin`,
exactly the file for download. Another compiler or kind of processor can round differently. Then the check number is another one.

The scenes are drawn by the Game Boy benchmark's source (`host.c` and its headers, `enc.c`, `grey.py`, unchanged). `prog.py`, `pack.py`, `sound.py` and `page.py`
are the Game Boy's, changed for the Mega Duck. `music.wav` is the Game Boy's with the farts 1.7 dB quieter.

`level.sh` checks how loud a run is. The emulator's sound is at 384000 Hz: `bash source/level.sh run.s16 384000`.
