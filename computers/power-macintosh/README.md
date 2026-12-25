# Power Macintosh Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Power Macintosh Benchmark.iso](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/power-macintosh/Power%20Macintosh%20Benchmark.iso)** (2.5 MB, a start disc for a Power Macintosh with a G3 or G4 processor)

No Mac OS and no file of Apple is needed. It starts in QEMU, which has its own free start program:

```sh
qemu-system-ppc -M mac99 -cpu g4 -m 256 -cdrom "Power Macintosh Benchmark.iso" -boot d
qemu-system-ppc -M g3beige -m 128 -cdrom "Power Macintosh Benchmark.iso" -boot d
```

The first line is a G4, the second one a G3. Give it at least 128 MB of memory. It can't run in SheepShaver, which starts only Mac OS itself. For the older Macintosh there is the [Macintosh Benchmark](../macintosh/).

It plays by itself, needs no button, and stays on its result page. A run takes **about 48 seconds** at full speed, from the title page to the results.

**No watch is needed in QEMU:** the game measures itself with a clock that runs in real time there. In an emulator where that clock slows down together with the game, take the time with a watch, from the start of FLIGHT to the result page. At full speed it is 44 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | mountains and lakes from a map of heights with 512 by 512 places, smoothed near the viewer, 240 ships in any size |
| RACE | a bending road and grass from smoothed pictures, with haze, 24 cars and 60 trees |
| CROWD | the whole screen drawn anew from a garden, 420 figures that bump into each other, 60 half transparent crystals |
| BATTLE | a maze with smoothed walls, floor and ceiling, one ray for each column, 60 robots, 80 sparks |

Everything is drawn by the processor, in 640 by 480 points and real colours, 30 pictures a second. Each scene lasts 11 seconds. **The game has no sound.**

## The result page

| Name | Meaning |
|---|---|
| SCORE = 44000 / seconds | 1000 at full speed, and not more. |
| FPS, LOWEST | Pictures a second, and the fewest in one second. 30 is full speed (29.9 is right too). |
| BUSY % | How much of the time the emulated processor worked. This still tells fast computers apart when all run at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `4774CA13`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in QEMU 11.1.2 on a computer gave the right number at full speed, as a G4 and as a G3.

It has not been run in another emulator, or on a real Power Macintosh, which may not start the disc. An Anbernic RG35XX SP has no emulator for this computer.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with gcc-powerpc-linux-gnu, gcc, genisoimage, python3, numpy and Pillow. Two builds on the computer where it was made gave the same file. We haven't built it on a second one.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, tables and letters were all made for our benchmark games. It isn't made or approved by Apple.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
