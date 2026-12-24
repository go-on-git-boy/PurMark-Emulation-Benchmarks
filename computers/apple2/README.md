# Apple II Benchmark, version 1

**[Download Apple II Benchmark.do](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/computers/apple2/Apple%20II%20Benchmark.do)** (a disc image of 140 KB)

For an Apple II Plus, //e or later with 48 KB and one disc drive. It starts by itself when the computer is switched on with the disc in drive 1.

It needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Loading takes about 6 seconds before that.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The computer has no clock, so the game
can't know how long a run really took. At full speed it is 42 seconds.

![The four scenes and the result page](pictures.png)

## The scenes

Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed. Each step is one new picture.

| Scene | Pictures | What it loads |
|---|---|---|
| FLIGHT | 36 | hills and three ships made of lines, the whole picture is cleared and drawn again every time |
| RACE | 60 | a bending road, 96 lines drawn again every time, 3 cars and 6 trees in five sizes |
| CROWD | 79 | 24 figures that run and turn round, each moved by single points |
| BATTLE | 86 | a maze, one ray for each of 32 strips over 160 lines, robots and shots |

All scenes use the fine graphics (280 x 192) with two pages in turn, and make a sound with the loudspeaker after every picture. Once
loaded, the game works with the hardware only and uses no ROM.

The scenes run as fast as the processor can go, and their lengths are set for its normal speed of 1.02 MHz. **Leave the emulator's
processor speed at normal.** A faster setting makes the run shorter and the score higher.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| PICTURES, APPLE FPS | How many pictures each scene has, and how many a second that is at 1.02 MHz (3.4, 5.7, 7.5 and 8.2). **These are fixed numbers and not measured.** |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `B87920E0`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run so far only on computers, in the AppleWin core for RetroArch: the official x86 core of 2026-12-24 with its default settings, the
  official arm64 core, and a build of commit 21727fe as Apple II Plus, //e and enhanced //e. All full runs gave the right SAME RUN CHECK.
- It has not been run on a handheld or on a real Apple II yet.
- The first Apple II of 1977 doesn't start discs by itself, so the game doesn't start there on its own.
- Now and then the upper part of the screen still shows the previous picture for a moment. The game changes pictures without waiting for
  the screen, because the models have no common signal for that. It has no effect on the result.

## Build

`bash source/build.sh` on Ubuntu 24.04 with the packages `cc65` (2.19), `python3` and `python3-pil`. This gives exactly the file
above. `bash source/build.sh test.do -DPART=2` repeats one scene (0 to 3) without an end, for measuring.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and disc image were all made for this game, also the first sector that loads the rest. The disc contains no
system software of the computer's maker.

One part by others is linked into it: small helpers from the library of the cc65 compiler ([zlib license](cc65-LICENSE.txt)).
