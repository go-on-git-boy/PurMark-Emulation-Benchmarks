# GP32 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download gp32.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/gamepark-gp32/gp32.zip)** (32 KB, for a GamePark GP32, in MAME)

Start this zip itself, don't unpack it. Two rules:

- **The file has to keep the name `gp32.zip`, and its folder must not be called `gp32`.** Otherwise MAME refuses it. A folder such as `gamepark-gp32` works.
- **If you have a real `gp32.zip` with the console's own start program, keep it, and don't put ours in its place.** Ours holds only our own start program and the game.

MAME warns about wrong check sums. That is expected.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.6 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 14 aircraft over hills with forest, glowing exhausts |
| RACE | 14 cars between houses, lamps and trees; up to about 1,000 textured pieces |
| CROWD | 12 jointed figures that chase each other between crates; about 1,250 pieces |
| BATTLE | 18 balls that hit each other, 4 large figures, 5 fires whose picture is calculated anew for every step, sparks, light beams; about 1,200 pieces |

All scenes: 320 x 240 points in 32,768 colours, textures, light, haze, water, 14 voices of sound. The console has no 3D chip, its processor draws everything. Each scene has 600 steps, and one picture is meant for every four steps.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4260 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 15, 14.5, 15 and 14.5. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `8BE01B17`** and "is right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in RetroArch's official x86 core of MAME (0.289). MAME calls its own GP32 unfinished. It is too heavy for most handhelds.

It has not been run on a handheld or on a real GP32, and there is no file for a real one here. Nobody has listened to its sound yet, only its loudness was measured. The short click at the very start comes from MAME.

<details>
<summary><b>Build</b></summary>

`bash source/gp32/build.sh OUTFOLDER` with Docker, or inside the image devkitpro/devkitarm, and python3. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, start program, pictures, models, sound and letters were all made for this game. It isn't made or approved by GamePark.

Parts by others that are linked into it:

- two small routines of the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
