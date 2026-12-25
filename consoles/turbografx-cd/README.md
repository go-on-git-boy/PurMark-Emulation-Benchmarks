# TurboGrafx-CD Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download TurboGrafx-CD Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/turbografx-cd/TurboGrafx-CD%20Benchmark.zip)** (8.5 MB, a disc for the TurboGrafx-CD / PC Engine CD (Super CD-ROM²), with our own start file)

Unpack it. Emulators want a "system card" for discs. That is a program by the maker and isn't in this download. Our own small `gexpress.pce` is enough for this game.

- **You have no system card:** put `gexpress.pce` into the emulator's system folder and name it `syscard3.pce`. Take it away again when you get a real one.
- **You have a real `syscard3.pce`: don't replace it.** Put `gexpress.pce` beside it under its own name, and set the core's option "CD BIOS" to "Games Express" for this game (Beetle PCE and Beetle PCE Fast).

Then open `TurboGrafx-CD Benchmark.cue`. The disc also carries the mark that a real system card looks for. That way is untested.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.2 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT, 60 pictures a second | land that comes nearer, every line of it is moved by itself, a ship, others that turn away from each other, flakes; 34 things |
| RACE, 30 | a road that bends line by line, cars and trees in six sizes, sorted by distance; 76 things |
| CROWD, 30 | figures that run, jump and push each other, the film, water in waves; 68 things |
| BATTLE, 20 | a maze, one ray for each column of 8 points, robots and sparks; 43 things |

The scenes are those of our [TurboGrafx-16 Benchmark](../turbografx-16/). New is what only the CD unit can do: music from the disc in every scene but CROWD, explosions from its sound chip, and in CROWD a film of 160 pictures that comes from the disc at 15 pictures a second.

The console shows 16 small things in a line. Where there are more, some are missing. That belongs to the console.

## The result page

| Name | Meaning |
|---|---|
| Speed in per cent | Divide 4220 by your measured seconds. 42.2 seconds are full speed. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60, 30, 30 and 20. |
| FILM | Pictures of the film a second, 14.7 to 15 at full speed. It shows how fast the emulated drive is. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `C20ECEA6`** and "AS IT SHOULD BE". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in the cores Beetle PCE Fast, Beetle PCE, Beetle SuperGrafx and Geargrafx (official x86 versions).

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 42.7 seconds from the first scene to the result page instead of 42.2, with at most 41 % of one processor core, in the core Beetle PCE Fast. It has not been run on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`LLVM_MOS=FOLDER bash source/build.sh OUTFOLDER` on Ubuntu 24.04 with llvm-mos (commit 5421e272), gcc, python3, numpy and Pillow. With another version of llvm-mos the program on the disc came out slightly different, and gave the same number. `film.bin` comes with the source, because making it needs our PlayStation 4 Benchmark's program and OpenGL.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, film, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by NEC or Hudson Soft.

Parts by others that are linked into it:

- the helper routines of llvm-mos (Apache 2.0 with LLVM exception)
