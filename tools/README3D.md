# PurMark tools for 3D consoles: one page

`pm` draws the show as flat pictures for consoles without 3D. `pm3` is its counterpart for consoles with a 3D chip: it takes the Dreamcast's own scene code, so scenes, figures, camera, colors and timing can't drift.

**Once on a computer:** `apt-get install -y ffmpeg imagemagick gcc libegl1 libegl-mesa0 libgl1-mesa-dri`, `python3 -m pip install numpy pillow`, emulator cores in a folder named by `CORES=`, the console's compiler (GameCube: devkitPro, or only Docker).

| Command | What it does |
|---|---|
| `./pm3 game gamecube` | makes the source, builds, runs it in the emulator, checks. One line when all is right |
| `./pm3 package gamecube made/gamecube` | folder for the public repository; the version before moves into `version-N/` |
| `./pm3 make` / `build` / `check` | the single steps |

Look at `made/NAME/check/side-by-side.jpg` before anything is shown. `run/host.c` now also runs cores that draw with a graphics chip (no window, no graphics card needed), so `pm check` works with them.

## A new 3D console
1. `consoles3d/NAME.toml`: name, check number, file, emulator core and its options, what differs.
2. `engine3d/NAME/`: a drawing and sound layer (GameCube: `gc.h`, `gcsound.h`), a `derive.py` that takes the chip parts out of the Dreamcast's `shapes.h`, `art.h` and `benchmark.c`, and a `build.sh`. This part is written by hand for every console; `gamecube/` is the pattern.
3. `./pm3 game NAME` until it says `ok`.

The Switch has no libretro core: `run/check_switch.py` runs it in Ryubing (`RYUBING=` path of the program; nix: `ryubing`).

The PlayStation 4 has a libretro core (shadPS4), but it draws too slowly without a graphics card to be filmed as it runs: `run/check_ps4.py` films picture by picture.
