# Vircon32 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Vircon32 Benchmark.v32](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/vircon32/Vircon32%20Benchmark.v32)** (22.3 MB, a cartridge for the free fantasy console Vircon32)

No other file is needed. The emulator shows its own start picture first.

**The official core for 64-bit handhelds wants desktop OpenGL, which an Anbernic RG35XX SP doesn't have, so it can't start there.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land in perspective, one stretched row of the map for every line of the picture, 70 turned and enlarged ships and saucers with shadows, 100 glowing shots |
| RACE | a road with bends and hills over 90 pieces, up to two stretched rows for every line, 24 cars, trees, lamps and people hidden by hills |
| CROWD | 200 people and beasts with shadows on a square, sorted by distance, 6 large lights |
| BATTLE | a maze, 320 textured columns from as many rays, 80 robots, explosions |
| Sound | a tune with drums, bass, melody and a long chord, engine and shots, up to 12 of the 16 channels |

Up to 12 of the 16 sound channels play at once. Each scene has 630 steps, 60 a second.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60 everywhere. |
| CPU, GPU | How much of the console's processor and picture chip the heaviest picture of the scene took: 26, 51, 48 and 82 % and 95, 89, 97 and 47 %. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `90306D4E`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in RetroArch's official x86 core of Vircon32 (October 2026).

It has not been run on a handheld. Nobody has listened to its sound yet, only its loudness was measured. The check number counts places, not colours.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Vircon32 Benchmark.v32"` on Ubuntu 24.04 with python3, numpy, Pillow and the [Vircon32 tools](https://github.com/vircon32/ComputerSoftware) (folder DevelopmentTools). We haven't built it on a second computer.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, sounds and letters were all made for this game. It isn't made or approved by the maker of Vircon32.

Parts by others that are linked into it:

- the small headers video.h, audio.h, time.h and math.h of the [Vircon32 tools](https://github.com/vircon32/ComputerSoftware), Copyright Javier Carracedo ([3-Clause BSD license](vircon32-LICENSE.txt))
