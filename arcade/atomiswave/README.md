# Atomiswave Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Atomiswave Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/atomiswave/Atomiswave%20Benchmark.zip)** (28 KB, for the Atomiswave, an arcade board made of Dreamcast parts)

Unpack this zip, but not the zips in it.

- **RetroArch, Flycast:** put `awbios.zip` into the folder `dc` of the system folder and open `dolphin.zip`.
- **MAME:** put both into the rom folder, then `mame dolphin`.

**The names belong to other things.** Arcade emulators start only games they know, so ours uses the names of an existing one (Dolphin Blue). Nothing of that game or of the board's real start program is inside. MAME warns about wrong check sums and starts it all the same. **If you have real files with these names, keep them, and don't put ours in their place.**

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

This is our [Dreamcast Benchmark](../../consoles/dreamcast/), version 2, on a cartridge: a big park of small pieces, the same four scenes and the same sounds. Each scene lasts 10.5 seconds, with 30 pictures a second.

## The result page

| Name | Meaning |
|---|---|
| 4275 / SECONDS = PER CENT | Divide 4275 by your measured seconds to get the speed. 42.8 seconds are 100 %. In MAME the page shows 4283, because its board runs a little differently. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 30 everywhere (29.9 is right too). |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `AD7C3860`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in the x86 cores of Flycast and MAME (0.289).

It has not been run on a handheld or on a real board. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash ../naomi/source/build.sh atomiswave OUTFOLDER` on Ubuntu 24.04 with gcc-sh4-linux-gnu and python3. The source is in the folder of the [Naomi Benchmark](../naomi/). Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Sammy or Sega.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
