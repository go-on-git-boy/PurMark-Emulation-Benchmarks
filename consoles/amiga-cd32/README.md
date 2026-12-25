# Amiga CD32 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Amiga CD32 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/amiga-cd32/Amiga%20CD32%20Benchmark.zip)** (2.1 MB, a disc with our own start file, for a Commodore Amiga CD32)

Unpack it. In RetroArch with the core PUAE, use a system folder of its own and put `cd32/kick40060.CD32` into it. Set the core option for the model to CD32 and open the `.cue`.

**If you already have files with these names, keep them, and don't put ours in their place.** Ours are made by us, with nothing of Commodore's in them. Our file starts only discs of this simple kind, no ordinary games.

**A real CD32 won't start the disc,** because it looks for a trademark file of Commodore's, which we left out. The disc also holds the game as an ordinary program called `BENCH`, which runs on an Amiga 1200 too, but slower.

It plays by itself, needs no button, and stays on its result page. A run takes **about 51 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 44 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Steps a second | What it loads |
|---|---|---|
| FLIGHT | 6.2 | mountains and lakes from a map of heights, drawn by the processor, turned into a picture by the Akiko chip, 40 ships, 256 colours |
| RACE | 12.5 | a bending road, 18 cars and 40 trees, copied by the blitter, 256 colours, music from the disc |
| CROWD | 16.6 | two picture layers of 16 colours that glide by hardware, 36 figures by the blitter, 14 crystals as sprites |
| BATTLE | 7.1 | a maze with textured walls, robots and explosions, drawn by the processor, Akiko again |

Music from the disc plays in RACE. Each scene lasts 11 seconds at full speed and always has the same steps.

**The steps a second are what the console itself can do. They don't mean that the emulator is slow.**

## The result page

| Name | Meaning |
|---|---|
| SCORE = 44000 / seconds | Divide 44000 by your measured seconds. 44 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 6.2, 12.5, 16.6 and 7.1. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `695BDDA0`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of PUAE (5.3.1), and in PUAE 2021. If a run there takes clearly less than 44 seconds, switch on VSync or "Sync to Exact Content Framerate". In MAME the screen stays black, we don't know why.

Version 1 ran on an Anbernic RG35XX SP with our own system, with the right check number: 44.1 seconds from the first scene to the result page, full speed is 44, with at most 97 % of one processor core, in the core PUAE 2021, with a free start program. It has not been run on a real console. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with gcc-m68k-linux-gnu 13, genisoimage, python3, numpy and Pillow. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. The start file was made for this game too. It isn't made or approved by Commodore or its successors.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
