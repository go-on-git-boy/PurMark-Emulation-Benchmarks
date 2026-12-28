# Apple II Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Apple II Benchmark.do](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/apple2/Apple%20II%20Benchmark.do)** (a disc image of 140 KB)

For an Apple II Plus, //e or later with 48 KB and one disc drive. It starts by itself when the computer is switched on with the disc in drive 1.

It needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. Loading takes about 6 seconds before that.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The computer has no clock, so the game can't know how long a run really took. At full speed it is 42 seconds.

![The four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| PICTURES, APPLE FPS | How many pictures each scene has, and how many a second that is at 1.02 MHz (2.3, 4.4, 4.0 and 6.2). **These are fixed numbers and not measured.** |
| SAME RUN CHECK | A number made from everything that moves. **Version 2 has to show `46D6DE63`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run on a computer, in RetroArch's official x86 core of AppleWin (December 2026) with its default settings. The full run gave the right SAME RUN CHECK. The other computers that AppleWin offers were tried with version 1 only.
- On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.9 seconds from the first scene to the result page instead of 42, with at most 48 % of one processor core, in a sped-up build of the emulator from our [H700 core pack](https://github.com/go-on-git-boy/h700-core-pack). It has not been run on a real Apple II.
- The first Apple II of 1977 doesn't start discs by itself, so the game doesn't start there on its own.
- Now and then the upper part of the screen still shows the previous picture for a moment. The game changes pictures without waiting for the screen, because the models have no common signal for that. It has no effect on the result.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and disc image were all made for this game, also the first sector that loads the rest. The disc contains no
system software of the computer's maker.

One part by others is linked into it: small helpers from the library of the cc65 compiler ([zlib license](cc65-LICENSE.txt)).
