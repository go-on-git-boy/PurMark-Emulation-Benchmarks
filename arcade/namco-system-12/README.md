# Namco System 12 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Namco System 12 Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/arcade/namco-system-12/Namco%20System%2012%20Benchmark.zip)** (351 KB, for the Namco System 12, an arcade board made of PlayStation parts)

Unpack this zip, but not what is in it. **MAME:** put `tekken3.zip` into the rom folder, then `mame tekken3`. In RetroArch open `tekken3.zip`. It takes a MAME from 2016 or later.

**The names belong to other things.** Arcade emulators start only games they know, so ours uses the names of an existing one (Tekken 3). Nothing of that game or of the board's real start program is inside. MAME warns about wrong check sums and starts it all the same. **If you have real files with these names, keep them, and don't put ours in their place.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it shows |
|---|---|
| FLIGHT | aircraft over land and water, 60 pictures a second |
| RACE | cars on a course, with a mirror, 60 |
| CROWD | many figures, 30 |
| BATTLE | 4 large robots, a film on the walls, 30 |

This is our [PlayStation Benchmark](../../consoles/ps1/), version 3, on the arcade board. Its own sound chip plays the sounds, served by a small H8 processor with our own program.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4201 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the board's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60, 60, 30 and 30. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `13165293`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 cores of MAME (0.289) and MAME 2016.

It has not been run on a handheld or on a real board. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash ../namco-system-11/source/build.sh 12 OUTFOLDER` on Ubuntu 24.04 with gcc-mipsel-linux-gnu, gcc-h8300-hms, python3 and numpy. The source is in the folder of the [System 11 Benchmark](../namco-system-11/). Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by Namco or Sony.

No library is linked in.
