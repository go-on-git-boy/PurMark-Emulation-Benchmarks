# PC-FX Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PC-FX Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/pcfx/PC-FX%20Benchmark.zip)**

Unpack it and copy `PC-FX Benchmark.cue` and `PC-FX Benchmark.bin` to your PC-FX games. Open the `.cue`.

**It has been run only with our own start ROM so far**, not with the console's real system ROM and not on a real console. The start
ROM is in the download, in the folder `start-rom`:

- `pcfx.rom` contains the game itself and starts it. It has nothing of the console's makers in it.
- To use it, copy it to the place where your emulator looks for the system ROM (RetroArch: the system folder).
- **It works only for this game. If you already have a `pcfx.rom` there, keep a copy and put it back afterwards.**

It needs no button and stays on its result screen. A run takes **46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result screen.** The PC-FX has no clock that shows
the real time, so the game can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result screen](pictures.png)

## The scenes

Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

| Scene | What it loads |
|---|---|
| FLIGHT | a turning, tilted landscape (a rotating background with new values for every line), ships in many sizes, three more backgrounds |
| RACE | a road that bends, shifted by an interrupt on every line, trees and cars in 8 sizes, two backgrounds |
| CROWD | 112 figures and 16 crystals in front of a film (the console's picture decoder), with mist that lets the film through |
| BATTLE | a maze with textured walls, drawn by the processor into a picture of 256 colours, robots and explosions |

All scenes play a tune on the 6 voices of the sound generator, and drums on the two ADPCM voices.

## The result screen

| Name | Meaning |
|---|---|
| SCORE = 42000 / SECONDS | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Version 2 shows 30.0, 30.0, 30.0 and 15.0. BATTLE is made for 15, because the console's own processor draws it. |
| SAME RUN CHECK | A number made from everything that moves. **Version 2 has to show `969C429F`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out. The check number doesn't notice wrong
pictures either, so compare them with the ones above.

## Where it runs

- Run on computers in Beetle PC-FX: RetroArch's official x86 core v0.9.36.5 c1650ba with its default settings, and
  builds of the same commit for x86 and arm64.
- All of these runs used `pcfx.rom` from this download, which holds the game. Starting the game from the disc itself is untested.
- The disc doesn't have the start text of the console's makers, so a real console may refuse it.
- Run on one handheld, an Anbernic RG35XX SP, with a sped-up build of the emulator, which is in our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack): 97 to 99 % speed in every scene with an older build, 98 % for the whole run with the newest one, and the right check number.

## Versions

- **2:** BATTLE has 150 steps instead of 300. In version 1 it took 17 seconds instead of 10, so a run at full speed scored only about
  850 instead of 1000. **Don't compare scores of versions 1 and 2.**
- **1:** first version, published on 23 December 2026 and replaced on the same day.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with `python3`, numpy and Pillow, and with
[v810-gcc](https://github.com/jbrandwood/v810-gcc) (commit 7d37f0e, GCC 4.9.4 and binutils 2.27) in the PATH. It writes the disc and
the start ROM into this folder. `bash source/build.sh OUTDIR -DPART=2` repeats one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, start ROM, pictures, film, tune, sounds and letters were all made for this game. No libraries are used. The compiler
adds a few arithmetic helpers from libgcc (GPL with the runtime library exception, which sets no conditions for the result).
