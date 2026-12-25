# Arduboy Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Arduboy Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/arduboy/Arduboy%20Benchmark.zip)** (the game is 18.7 KB and fits the 28 KB that an Arduboy leaves for games)

Unpack it and copy `Arduboy Benchmark.hex` to your Arduboy games. The text files are the licenses.

It starts by itself, needs no button and stays on its result screen. A run takes **46 seconds** at full speed, from the title page
to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result screen.** The Arduboy has no clock that
shows the real time, so the game can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result screen](pictures.png)

## The scenes

Each scene is always 300 steps of the game, made for 30 a second, whatever the speed. If the emulated console can't draw a picture
in time, the picture is left out and the step is still done.

| Scene | What it loads |
|---|---|
| FLIGHT | a landscape and ships of filled, shaded triangles, turned and lit |
| RACE | a road drawn line by line, trees and cars drawn in many sizes |
| CROWD | figures that run, jump and bump into each other over a moving background |
| BATTLE | walls and pillars in a room, one ray for each column of the screen |

All scenes play a tune with two voices, made by two timers that switch the speaker's two pins.

## The result screen

| Name | Meaning |
|---|---|
| SCORE=42000/SECONDS | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOW | Pictures a second in the console's own time, and the fewest in one second. They show whether the emulated console keeps up (30 is the goal), **not the speed of the emulator**. Version 1 shows 23.5, 29.5, 30.0 and 30.0. |
| CHECK | A number made from the positions of everything that moves. **Version 1 has to show `58CD3FE7`.** Another number means that the emulator calculated something differently. |
| RUN, THE FIRST or SAME AS LAST | How many runs there were, and whether the last one gave the same number. Kept in the console's save memory, if the emulator keeps it. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run on computers in Arduous: RetroArch's official x86 core of 2026-12-24 with its default settings, and builds of
  commit 831b83e for x86. All full runs gave the right CHECK.
- Run on one handheld, an Anbernic RG35XX SP, with a sped-up build of the emulator, which is in our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack). The check number was right.
- It has not been run on a real Arduboy yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with the packages `gcc-avr` (7.3.0), `binutils-avr` (2.26), `avr-libc` (2.0.0) and
`python3`. This gives exactly the game in the download. `bash source/build.sh test.hex -DPART=2` repeats one scene (0 to 3)
without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, tune and letters were all made for this game.

Two parts by others are linked into it: start code and small helpers of avr-libc ([modified BSD license](avr-libc-LICENSE.txt),
which has to come along with the game), and arithmetic helpers from libgcc (GPL with the runtime library exception, which sets no
conditions for the result).
