# Apple II Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Apple II Benchmark.do](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/apple2/Apple%20II%20Benchmark.do)** (a disc image of 140 KB)

For an Apple II Plus, //e or later with 48 KB and one disc drive. It starts by itself when the computer is switched on with the disc in drive 1.

It needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Loading takes about 6 seconds before that.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The computer has no clock, so the game
can't know how long a run really took. At full speed it is 42 seconds.

![The four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run draws about twice as much as in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

The load on the emulator stays about the same: the emulated processor was already busy all the time, so the new things are paid for with faster
drawing and,
where that wasn't enough, with fewer pictures a second.

</details>

## The scenes

Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. Each step is one new picture.

| Scene | Pictures | What it loads |
|---|---|---|
| FLIGHT | 24 | hills (8 by 11 corners) and six ships made of lines, the whole picture is cleared and drawn again every time |
| RACE | 46 | a bending road, 96 lines drawn again every time, 6 cars and 12 trees in five sizes |
| CROWD | 42 | 48 figures that run and turn round, each moved by single points |
| BATTLE | 65 | a maze, one ray for each of 32 strips over 160 lines, 16 robots and up to 10 shots |

All scenes use the fine graphics (280 x 192) with two pages in turn, and make a sound with the loudspeaker after every picture. Once
loaded, the game works with the hardware only and uses no ROM.

The scenes run as fast as the processor can go, and their lengths are set for its normal speed of 1.02 MHz. **Leave the emulator's
processor speed at normal.** A faster setting makes the run shorter and the score higher.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| PICTURES, APPLE FPS | How many pictures each scene has, and how many a second that is at 1.02 MHz (2.3, 4.4, 4.0 and 6.2). **These are fixed numbers and not measured.** |
| SAME RUN CHECK | A number made from everything that moves. **Version 2 has to show `46D6DE63`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run on a computer, in RetroArch's official x86 core of AppleWin (December 2026) with its default settings. The full run gave the right SAME RUN CHECK. The other
  computers that AppleWin offers were tried with version 1 only.
- On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.9 seconds from the first scene to the result page instead of 42, with at most 48 % of one processor core, in a sped-up build of the emulator from our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack). It has not been run on a real Apple II.
- The first Apple II of 1977 doesn't start discs by itself, so the game doesn't start there on its own.
- Now and then the upper part of the screen still shows the previous picture for a moment. The game changes pictures without waiting for
  the screen, because the models have no common signal for that. It has no effect on the result.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with the packages `cc65` (2.19), `python3` and `python3-pil`. This gives exactly the file
above. `bash source/build.sh test.do -DPART=2` repeats one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and disc image were all made for this game, also the first sector that loads the rest. The disc contains no
system software of the computer's maker.

One part by others is linked into it: small helpers from the library of the cc65 compiler ([zlib license](cc65-LICENSE.txt)).
