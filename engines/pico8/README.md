# PICO-8 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PICO-8 Benchmark.p8](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/pico8/PICO-8%20Benchmark.p8)** (41 KB, a cartridge for PICO-8, as text)

No other file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run is much heavier, and there are no levels to choose: twice the view distance in FLIGHT and RACE, land and walls drawn for every point instead of every
second one, a floor and a ceiling of tiles in BATTLE, twice as many ships, cars and robots, and four times as many figures. **Results of version 1 can't be compared.**

</details>

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | land of 128 x 128 heights in perspective, 128 columns and about 50 rows to the horizon, 28 ships and saucers, shots |
| RACE | a road with bends and hills drawn line by line, 92 pieces deep, 28 cars, trees and lamps on both sides |
| CROWD | 240 figures and beasts on a tiled square, sorted by depth, shots that hit |
| BATTLE | a maze with textured walls, one ray for every point, floor and ceiling worked out point by point, 36 robots and figures hidden behind walls column by column |

Three voices of music and drums play all the time, the fourth has the blasts. Their noise is made by chance and may differ from run to run. Each scene has 315 steps, 30 a second.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| PICTURES DRAWN OF 315 | How many of the 315 pictures of each scene the console asked for. PICO-8 leaves some out when it is too slow. Retro8 and FAKE-08 never do, so there it is always 315. |
| SAME RUN CHECK | A number made from everything that moves. **Version 2 has to show `E079A451`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of Retro8, and in FAKE-08.

By calculation it needs 19 to 35 % of one processor core of an Anbernic RG35XX SP on average in Retro8, and the slowest single picture 74 % of its time. That is not a measurement, and Retro8 has not been run there. On that handheld, version 2 took 55.1 seconds in the core FAKE-08, which is 76 % speed, with at most 57 % of one processor core and the right check number. So the slowness comes from the emulator, not from too little power. Our [faster FAKE-08 core](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/pico8-fake08) took 42.2 seconds there in its version 2, which is 99 % speed, and saved states work in it. Its version 1 took 42.7 seconds. Version 1 of the benchmark ran at full speed there in the core FAKE-08 (measured in its last three scenes).

It has not been run in the real PICO-8, for which we have no license. That one limits how much a program may calculate. By our estimate FLIGHT and BATTLE want more than it allows, so it would leave pictures out there.

Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "PICO-8 Benchmark.p8"` on Ubuntu 24.04 with python3 and numpy (2.5.3). This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, music and sounds were all made for this game. It isn't made or approved by the makers of PICO-8.

No library is in the file.
