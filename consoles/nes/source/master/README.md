# How plain.npz was made
The Dreamcast game's own drawing code, run on a computer. It draws every material in one color, light in three steps and a dark line around everything (`outplain` and `plain_` in host.c). Unpack the source of the Dreamcast version beside this file, `python3 make.py source`, put `scenes-changed.h` in place of `build/scenes.h` (it can hold the camera still and leave out parts), then
`gcc -O3 -march=native -ffast-math -w -fno-strict-aliasing pics.c -o pics -lm`, the same for host.c, and `python3 master.py`.
