# PS Vita Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PS Vita Benchmark.vpk](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/vita/PS%20Vita%20Benchmark.vpk)** (66 KB, for the emulator Vita3K)

**Vita3K wants Sony's own system software to be installed before it starts any game** (see the emulator's help). It is not in this download. The game needs nothing from it: we ran it with empty folders in its place.

**This console is too heavy for an Anbernic RG35XX SP.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**No watch is needed:** this emulator gives the game the real time.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 110 aircraft over hills with a forest of up to 2,000 solid trees, glowing exhausts; about 440 draws and 295,000 corner points a picture |
| RACE | 80 cars on a road between houses and lamps; about 1,070 draws, 279,000 points |
| CROWD | 72 jointed figures (10 parts each) that chase and push each other between crates; about 2,300 draws, 183,000 points |
| BATTLE | 280 balls that hit each other, 2,000 sparks, 28 fires whose picture is calculated anew for every step, light beams; the view is drawn into a picture first, which is then laid over itself five more times so that bright things shine; about 1,100 draws, 719,000 points |

All scenes: 960 by 544 points, light and haze as layers of their own, water, 14 voices of sound. Each scene has 600 steps, 60 a second. When the emulator is slow, up to four steps share one picture. If it is slower than that, the run takes longer.

## The result page

| Name | Meaning |
|---|---|
| REAL FPS, LOWEST | Pictures a second of **real time**, and the fewest in one second. 60 is full speed. |
| THE RUN TOOK | Real seconds from FLIGHT to the result page, 42 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `E2E5C054`** and "is right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in the official x86 libretro core of Vita3K (0.2.1). That computer had no graphics chip and reached only 2 to 7 pictures a second, so **full speed with pictures hasn't been seen**. A test version that draws no scenes ran at 60 pictures a second there.

In a second test, inside RetroArch itself with empty folders in place of the system software, the core stopped at the start. We don't know why yet.

It has not been run on a real PS Vita. Nobody has listened to its sound yet, only its loudness was measured. An error line about a missing font module is harmless.

<details>
<summary><b>Build</b></summary>

`bash source/vita/build.sh "PS Vita Benchmark.vpk"` with Docker, or inside the image vitasdk/vitasdk (of 2026-08-25). Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, sound and letters were all made for this game. It isn't made or approved by Sony.

Parts by others that are linked into it:

- [libvita2d](https://github.com/xerpi/libvita2d), Copyright (c) 2015 Sergi Granell ([MIT license](libvita2d-LICENSE.txt))
- the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception
