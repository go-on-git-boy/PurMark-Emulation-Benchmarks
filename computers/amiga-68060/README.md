# Amiga 68060 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Amiga 68060 Benchmark.adf](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/amiga-68060/Amiga%2068060%20Benchmark.adf)** (880 KB, a start disk for a fast Amiga: A1200 or A4000 with a 68060 or 68040 and 4 MB of fast memory)

No system file is needed.

- **RetroArch, PUAE:** set these core options and start it again: Model **A4000/040**, CPU Model **68060**, CPU Compatibility **Normal**, CPU Speed **+100%**. With Floppy Speed 800x it loads faster. With the standard settings the game runs too, but the emulated Amiga is slower, and every scene takes longer.
- **FS-UAE:** `fs-uae --amiga_model=A4000/040 --cpu=68060 --fast_memory=8192 --floppy_drive_0="Amiga 68060 Benchmark.adf"`

For the Amiga 500 there is the [Amiga Benchmark](../amiga/).

It plays by itself, needs no button, and stays on its result page. A run takes **about 48 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 44 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Steps a second | What it loads |
|---|---|---|
| FLIGHT | 6.2 | mountains and lakes from a map of heights with 512 by 512 places, 110 ships in any size |
| RACE | 8.3 | a bending road and grass from pictures, point by point, with haze, 24 cars and 60 trees |
| CROWD | 6.2 | the whole screen drawn anew from a garden of 1024 by 512 points, 100 figures, 10 crystals |
| BATTLE | 5.5 | a maze with textured walls, floor and ceiling, 40 robots, sparks |

The picture has 640 by 400 points in 256 colours. The processor draws everything in its own memory and then turns it into the Amiga's picture. Four voices play a tune, bass, chords and drums. Each scene lasts 11 seconds.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 44000 / seconds | Divide 44000 by your measured seconds. 44 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 6.2, 8.3, 6.2 and 5.5. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `077CEF0F`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of PUAE (5.3.1) and in FS-UAE (3.2.35). PUAE 2021 stopped at once with these settings, we don't know why.

This is a heavy one: even a computer had little time to spare. It has not been run on a handheld or on a real Amiga. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with gcc-m68k-linux-gnu 13, python3, numpy and Pillow. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Commodore or its successors.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
