# C64 Benchmark, version 2, and C128 Benchmark, version 1

- **[Download C64 Benchmark.prg](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/computers/c64-c128/C64%20Benchmark.prg)** (34 KB), version 2, for the Commodore 64
- **[Download C128 Benchmark.prg](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/computers/c64-c128/C128%20Benchmark.prg)** (30 KB), version 1, for the Commodore 128 in its own mode, with the 40 column picture

They are two versions of one game and **no longer the same run**: the C64 game draws about twice as much. The C128 game stays version 1, because its
emulator already needs up to 92 % of one processor core of an Anbernic RG35XX SP in the heavy scenes. Don't compare their results. Both need a **PAL** machine. LOAD the file and type `RUN`. Most emulators do that by themselves
when they open it.

It needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Loading comes before that.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** These computers have no clock that shows
the real time, so the game can't know how long a run really took. At full speed it is 42 seconds.

C64 Benchmark, version 2:

![The title page, the four scenes and the result page of the C64 game](pictures.png)

C128 Benchmark, version 1 (the first picture is the title page of the C64 game of that version):

![The title page, the four scenes and the result page of the C128 game](pictures-c128.png)

## New in version 2 of the C64 game

The one run draws about twice as much as in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

The load on the emulator stays about the same: the emulated processor was already busy all the time, so the new things are paid for with faster
drawing and, where that wasn't enough, with fewer pictures a second.

## The scenes

Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

| Scene | C64, version 2 | C128, version 1 |
|---|---|---|
| FLIGHT | hills (8 by 11 corners) and six ships made of lines in a picture of 256 x 160 points, two pictures in turn, clouds and explosions as sprites | the same with fewer hills and three ships |
| RACE | a bending road: position, grass and line colour change on each of 96 lines, 12 cars and trees calculated and the 6 nearest shown as sprites, hills that move at another speed | the same road, 8 sprites in several sizes |
| CROWD | 32 figures (the 8 sprites are used four times on the way down, and once more for the bar), blocks and hills that move at two speeds | 24 figures |
| BATTLE | a maze, one ray for each of 32 strips in a picture with 4 colours, 16 robots and up to 10 shots calculated, at most 8 of them shown as sprites | the same maze with fewer robots and shots |

All scenes play a tune on the three voices of the SID sound chip, with a changing pulse width, saw, noise and a moving filter. The
screen interrupts the processor at several lines of every picture.

The C128 program also switches the processor to 2 MHz below every picture and back, and uses the C128's memory chip. Once loaded, the game works with the hardware only. From the computer's ROMs it takes just the letters of the title and result pages.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| C64 FPS or C128 FPS, lowest | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. The C64 game shows 2.3, 6.2, 8.3 and 3.8, the C128 game 4.1, 10.0, 12.5 and 6.2, as planned for each scene. |
| SAME RUN CHECK | A number made from everything that moves. **The C64 game has to show `07DABD46`, the C128 game `EF53E96C`**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run on a computer, in RetroArch's official x86 cores of VICE 3.10 (commit cd72607) with their default settings: the C64
  game in x64, the C128 game in x128. All full runs gave the right SAME RUN CHECK. In x64sc only version 1 of the C64 game was tried.
- Both games ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check numbers: 42.2 seconds for the C64 game, with at most 37 % of one processor core, and 42.0 seconds for the C128 game, with at most 92 %. There, "Restart" broke the C128 game in the usual core. A [repaired and faster one](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/c128-vice-x128) hasn't run on the handheld yet. Neither game has been run on a real C64 or C128.
- It is made for PAL, 50 pictures a second. It wasn't tried on an NTSC machine, where it would run about 20 % faster.
- The 80 column picture of the C128 is not used.

## Build

On Ubuntu 24.04 with the packages `cc65` (2.19), `python3` and `python3-pil`. This gives exactly the two files above.

- C64, version 2: `bash source-c64-v2/build.sh "C64 Benchmark.prg"`
- C128, version 1: `bash source/build.sh OUTDIR`. It also builds version 1 of the C64 game. `-DPART=2` behind it repeats one scene (0 to 3) without an end, for measuring.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, sprites, maze and tune were all made for this game. The title and result pages use the letters of the computer's own ROM.

One part by others is linked into it: small helpers from the library of the cc65 compiler ([zlib license](cc65-LICENSE.txt)).
