# Zeebo Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Zeebo Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/zeebo/Zeebo%20Benchmark.zip)** (57 KB, for the Zeebo, in the emulator Zeebx)

**Don't unpack the download.** Open the zip in Zeebx as it is, in the program or in its RetroArch core. No system file is needed. At the start a bar grows for a second or two.

A real Zeebo starts only programs that its maker has signed. This one isn't, so it can't run there.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Full speed | What it loads |
|---|---|---|
| FLIGHT | 60 | a land with mountains and water, 12 ships with light trails |
| RACE | 60 | a course with 8 cars, trees, a town, and a mirror that draws the course a second time to the back |
| CROWD | 30 | 18 jointed dancers, drawn twice because the floor mirrors them, beams and coloured lamps |
| BATTLE | 30 | 4 walking machines, a town around them, up to 400 sparks, fire and smoke |

The picture has 640 by 480 points and is drawn by the 3D chip with three lamps and fog. The processor mixes the music and the noises. Each scene has 600 steps, whatever the speed.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| GAME FPS, LOWEST | Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 60, 60, 30 and 30. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `6285B3CB`** and RIGHT. Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Two full runs on a computer gave the right number in the RetroArch core of Zeebx 0.8.0, and our test program for the PC gives the same one.

It has not been run on a handheld or with a graphics chip: that computer had none. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Zeebo Benchmark.zip"` with Docker (image devkitpro/devkitarm) and python3. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, shapes, sounds and letters were all made for our benchmark games. Nothing of the console's development kit, its maker or Qualcomm is in it, and it isn't made or approved by them.

Parts by others that are linked into it:

- a few routines of the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
