# How master.npz was made
The Dreamcast game's own drawing code, run on a computer. Unpack the source of the Dreamcast version beside this file, `python3 make.py source`, put `scenes-changed.h` in place of `build/scenes.h` (it can hold the camera still and leave out parts), then
`gcc -O3 -march=native -ffast-math -w -fno-strict-aliasing pics.c -o pics -lm` and `python3 master.py`.
title, titlet, mouth: the title page without and with letters and the mouth of the result page, 256 by 240, from host.c (`NOTEXT=1 W=256 H=240 ./host 4 60`, `./host 5 300`).
