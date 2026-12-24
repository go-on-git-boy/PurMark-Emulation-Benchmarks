# C64 Benchmark and C128 Benchmark, version 1

- **[Download C64 Benchmark.prg](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/computers/c64-c128/C64%20Benchmark.prg)** (35 KB) for the Commodore 64
- **[Download C128 Benchmark.prg](https://github.com/go-on-git-boy/emulator-benchmark-roms/raw/main/computers/c64-c128/C128%20Benchmark.prg)** (30 KB) for the Commodore 128 in its own mode, with the 40 column picture

It is one game made for two computers. Both need a **PAL** machine. LOAD the file and type `RUN`. Most emulators do that by themselves
when they open it.

It needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Loading comes before that.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** These computers have no clock that shows
the real time, so the game can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

| Scene | What it loads |
|---|---|
| FLIGHT | hills and three ships made of lines in a picture of 256 x 160 points, two pictures in turn, clouds and explosions as sprites |
| RACE | a bending road: position, grass and line colour change on each of 96 lines, 8 sprites in several sizes, hills that move at another speed |
| CROWD | 24 figures (the 8 sprites are used three times on the way down, and a fourth time for the bar), blocks and hills that move at two speeds |
| BATTLE | a maze, one ray for each of 32 strips in a picture with 4 colours, robots and shots as sprites |

All scenes play a tune on the three voices of the SID sound chip, with a changing pulse width, saw, noise and a moving filter. The
screen interrupts the processor at several lines of every picture.

The C128 program also switches the processor to 2 MHz below every picture and back, and uses the C128's memory chip. Otherwise both do
the same. Once loaded, the game works with the hardware only. From the computer's ROMs it takes just the letters of the title and result pages.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| C64 FPS or C128 FPS, lowest | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Version 1 shows 4.1, 10.0, 12.5 and 6.2, as planned for each scene. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `EF53E96C`** on both computers, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run so far only on a computer, in RetroArch's official x86 cores of VICE 3.10 (commit cd72607) with their default settings: the C64
  game in x64 and x64sc, the C128 game in x128. All full runs gave the right SAME RUN CHECK.
- It has not been run on a handheld, or on a real C64 or C128 yet.
- It is made for PAL, 50 pictures a second. It wasn't tried on an NTSC machine, where it would run about 20 % faster.
- The 80 column picture of the C128 is not used.

## Build

`bash source/build.sh` on Ubuntu 24.04 with the packages `cc65` (2.19), `python3` and `python3-pil`. This gives exactly the two files
above. `bash source/build.sh OUTDIR -DPART=2` repeats one scene (0 to 3) without an end, for measuring.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, sprites, maze and tune were all made for this game. The title and result pages use the letters of the computer's own ROM.

One part by others is linked into it: small helpers from the library of the cc65 compiler ([zlib license](cc65-LICENSE.txt)).
