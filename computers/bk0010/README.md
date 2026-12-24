# BK-0010 Benchmark, version 1

**[Download BK-0010 Benchmark.bin](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/computers/bk0010/BK-0010%20Benchmark.bin)** (10 KB, for an Elektronika BK-0010 with 32 KB)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Starting the computer comes before that.

**The emulator needs copyrighted system files that are not in this download: `MONIT10.ROM` and `FOCAL10.ROM`, in the folder `bk` of the system folder.** We ran the game only with a small start file of our own
(in `source/testrom`; one endless loop). **It is untested with the real files.**

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's
own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 1.0 | hills made of lines, ships |
| RACE | 0.6 | a bending road, cars and hills |
| CROWD | 0.6 | 8 to 10 figures that run and jump, hills behind |
| BATTLE | 0.4 | a maze, one ray for each strip of the picture, robots |

Sound: none. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

- The picture is made of 128 by 96 blocks in four colours.
- The file name must not hold the words BASIC or FOCAL, the emulator would choose another computer.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above.|
| CHECK | A number made from everything that moves and from the picture. **Version 1 has to show `35F3A317`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: bk 1.0 (commit 92042a7), with our own start files.

It has not been run on a handheld or on a real computer yet.

## Build

`PDP=/path/to/pdp11/bin bash source/build.sh "BK-0010 Benchmark.bin"` on Ubuntu 24.04 with python3, Pillow, and binutils 2.42 and gcc 13.3.0 for the pdp11
(`source/toolchain.sh` builds both from Ubuntu's source packages). Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze were all made for this game. No logo or program of the computer's maker is in it,
and the game isn't made or approved by the makers of the BK-0010.

No library is linked in.
