# C64 Benchmark and C128 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

- **[Download C64 Benchmark.prg](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/c64-c128/C64%20Benchmark.prg)** (34 KB), version 2, for the Commodore 64
- **[Download C128 Benchmark.prg](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/c64-c128/C128%20Benchmark.prg)** (29 KB), version 2, for the Commodore 128 in its own mode, with the 40 column picture

They are one game for two computers, with the same run, the same scenes and the same check number. Both need a **PAL** machine. LOAD the file and type `RUN`. Most emulators do that by themselves
when they open it.

It needs no button and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Loading comes before that.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** These computers have no clock that shows
the real time, so the game can't know how long a run really took. At full speed it is 42 seconds.

C64 Benchmark, version 2:

![The title page, the four scenes and the result page of the C64 game](pictures.png)

C128 Benchmark, version 2:

![The title page, the four scenes and the result page of the C128 game](pictures-c128.png)

<details>
<summary><b>New in version 2</b></summary>

The one run draws about twice as much as in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

The load on the emulator stays about the same: the emulated processor was already busy all the time, so the new things are paid for with faster
drawing and, where that wasn't enough, with fewer pictures a second.

</details>

## The scenes

Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

| Scene | What it loads |
|---|---|
| FLIGHT | hills (8 by 11 corners) and six ships made of lines in a picture of 256 x 160 points, two pictures in turn, clouds and explosions as sprites |
| RACE | a bending road: position, grass and line colour change on each of 96 lines, 12 cars and trees calculated and the 6 nearest shown as sprites, hills that move at another speed |
| CROWD | 32 figures (the 8 sprites are used four times on the way down, and once more for the bar), blocks and hills that move at two speeds |
| BATTLE | a maze, one ray for each of 32 strips in a picture with 4 colours, 16 robots and up to 10 shots calculated, at most 8 of them shown as sprites |

All scenes play a tune on the three voices of the SID sound chip, with a changing pulse width, saw, noise and a moving filter. The
screen interrupts the processor at several lines of every picture.

The C128 program also switches the processor to 2 MHz below every picture and back, and uses the C128's memory chip. Once loaded, the game works with the hardware only. From the computer's ROMs it takes just the letters of the title and result pages.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| C64 FPS or C128 FPS, lowest | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Both games show 2.3, 6.2, 8.3 and 3.8, as planned for each scene. |
| SAME RUN CHECK | A number made from everything that moves. **Version 2 has to show `07DABD46` on both computers**, and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version, so compare only results of the same version.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

- Run on a computer, in RetroArch's official x86 cores of VICE 3.10 (commit cd72607) with their default settings: the C64
  game in x64, the C128 game in x128. All full runs gave the right SAME RUN CHECK. In x64sc only version 1 of the C64 game was tried.
- The C64 game ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds, with at most 37 % of one processor core.
- Version 1 of the C128 game ran on the same handheld at full speed, with at most 92 % of one processor core, but "Restart" broke it in the usual core. A [repaired and faster one](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/c128-vice-x128) needs about 45 % for either version by calculation. It ran version 1 on the handheld at full speed too, 41.8 seconds, with at most 53 %, and "Restart" worked. Version 2 ran there in 42.4 seconds, also with at most 53 %, and showed the right check number.
- Neither game has been run on a real C64 or C128.
- It is made for PAL, 50 pictures a second. It wasn't tried on an NTSC machine, where it would run about 20 % faster.
- The 80 column picture of the C128 is not used.

<details>
<summary><b>Build</b></summary>

On Ubuntu 24.04 with the packages `cc65` (2.19), `python3` and `python3-pil`. This gives exactly the two files above.

- C64: `bash source/build.sh "C64 Benchmark.prg" 64`
- C128: `bash source/build.sh "C128 Benchmark.prg" 128`

`-DPART=2` behind it repeats one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, sprites, maze and tune were all made for this game. The title and result pages use the letters of the computer's own ROM.

One part by others is linked into it: small helpers from the library of the cc65 compiler ([zlib license](cc65-LICENSE.txt)).
