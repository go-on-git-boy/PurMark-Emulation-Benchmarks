# PICO-8 Benchmark, version 1

**[Download PICO-8 Benchmark.p8](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/engines/pico8/PICO-8%20Benchmark.p8)** (40 KB, a cartridge for PICO-8, as text)

No other file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | land of 64 x 64 heights in perspective, 64 columns deep to the horizon, 14 ships and saucers, shots |
| RACE | a road with bends and hills drawn line by line, 46 pieces deep, 14 cars, trees and lamps on both sides |
| CROWD | 60 figures and beasts on a tiled square, sorted by depth, shots that hit |
| BATTLE | a maze with textured walls, one ray for every two points, 18 robots and figures hidden behind walls column by column |

Three voices of music and drums play all the time, the fourth has the blasts. Their noise is made by chance and may differ from run to run. Each scene has 315 steps, 30 a second.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| PICTURES DRAWN OF 315 | How many of the 315 pictures of each scene the console asked for. PICO-8 leaves some out when it is too slow. Retro8 and FAKE-08 never do, so there it is always 315. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `ED8085EB`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of Retro8, and in FAKE-08.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 31.2 seconds from the second scene to the result page instead of 31.5, with at most 36 % of one processor core, in the core FAKE-08. It has not been run in the real PICO-8, for which we have no license. Nobody has listened to its sound yet, only its loudness was measured.

## Build

`bash source/build.sh "PICO-8 Benchmark.p8"` on Ubuntu 24.04 with python3 and numpy (2.5.3). This gives exactly the file above.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, music and sounds were all made for this game. It isn't made or approved by the makers of PICO-8.

No library is in the file.
