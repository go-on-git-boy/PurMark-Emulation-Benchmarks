# render: the Dreamcast master drawn on this computer, any step, any layer, any size
    tar xzf render.tgz; tar xzf .../emulator-benchmark-roms/dreamcast/source.tgz
    python3 make.py source && gcc -O3 -march=native -ffast-math -w -fno-strict-aliasing host.c -o host -lm
    ./host SCENE STEP [LAST EVERY] > out.raw     # SCENE 0 FLIGHT, 1 RACE, 2 CROWD, 3 BATTLE, 4 title, 5 the mouth of the result page; STEP 0-600
Output: 320x240, four bytes a point (red, green, blue, cover). Environment: W, H, OVER (points averaged, 4), NOSHADOW=1,
LAYERS = bits of what is drawn. The bits are the MARK(n) numbers in scenes.h, bit 16 is everything see-through (mist, beams, fire, sparks).
RACE: 1 sky and road, 2 teeth, 3 cars, 4 finish line and eye. FLIGHT: 1 sky and land, 2 loudspeakers, 3 people, 4 strings and eye, 5 chain of cats.
CROWD: 1 walls, stage, curtains, 2 comedian and microphone, 3 laughter, 4 audience. BATTLE: 1 sky and stage, 2 loudspeakers and screens, 3 frame and guitar, 4 strings, 5 kittens, 6 coffin, band, candles, 7 audience.
One figure alone: write a small C file with `#define TOOL` and `#include "host.c"`, call begin_(), size(), view(), lights(), model() or car() or player(), lay(), out().
Checked by eye against the recorded Dreamcast run: same picture (steps start about half a second after the video's scene cut).
