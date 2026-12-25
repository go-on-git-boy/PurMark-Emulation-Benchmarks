# Naomi 2 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Naomi 2 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/naomi2/Naomi%202%20Benchmark.zip)** (30 KB, for the Naomi 2, a Naomi with a geometry chip and a second picture chip)

Unpack this zip, but not the two zips in it. In RetroArch with the core Flycast, put `naomi2.zip` into the folder `dc` of the system folder and open `wldrider.zip`.

In MAME it starts, but most of the picture is missing, because MAME doesn't draw what the geometry chip makes.

**The names belong to other things.** Flycast starts only games it knows on this board, so ours uses the names of an existing one (Wild Riders). Nothing of that game or of the board's real start program is inside. **If you have real files with these names, keep them, and don't put ours in their place.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (STAGE) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42.8 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it shows |
|---|---|
| STAGE | the park from a high box, then a ride |
| FIGHT | 2 large fighters, sparks |
| TEAM | 4 fighters |
| SUPER | 4 fighters with shadows, large beams and glows |

It is version 1 of our [Naomi Benchmark](../naomi/), rebuilt for the geometry chip: the park lies in that chip's memory, is shown nine times over up to the horizon, and is lit by a sun and seven coloured lamps that wander through it. Each picture has 55,000 to 90,000 pieces. The second picture chip gets no work of its own.

## The result page

| Name | Meaning |
|---|---|
| 4282 / SECONDS = PER CENT | Divide 4282 by your measured seconds to get the speed. 42.8 seconds are 100 %. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30 everywhere (30.1 is right too). |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `AD7C3860`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

A full run on a computer gave the right number in the x86 core of Flycast.

It was tried on an Anbernic RG35XX SP in Flycast, but it is **far too slow** there: the first scene alone took 86 seconds instead of about 10.

It has not been run on a real board, where half of the picture might be missing. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh naomi2 OUTFOLDER` on Ubuntu 24.04 with gcc-sh4-linux-gnu and python3. This gives exactly the two files of the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Sega.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
