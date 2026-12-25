# Amiga PowerPC Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Amiga PowerPC Benchmark.elf](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/amiga-powerpc/Amiga%20PowerPC%20Benchmark.elf)** (1.9 MB, a program for the AmigaOne with a PowerPC G4, only in the emulator QEMU)

**It works only in QEMU (version 10 or later). A real AmigaOne would show no picture,** because the game drives only the graphics card that QEMU has. No AmigaOS and no other file is needed:

```sh
qemu-system-ppc -M amigaone -kernel "Amiga PowerPC Benchmark.elf"
```

Other PowerPC Amigas don't work. For Amigas with a 68060 there is the [Amiga 68060 Benchmark](../amiga-68060/).

It plays by itself, needs no button, and stays on its result page. A run takes **about 48 seconds** at full speed, from the title page to the results.

**No watch is needed:** the game measures itself with a clock that runs in real time in QEMU.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | mountains and lakes from a map of heights with 512 by 512 places, seen twice as far, 240 ships in any size |
| RACE | a bending road and grass from pictures, softened between their points, with haze, 24 cars and 60 trees |
| CROWD | the whole screen drawn anew from a garden of 1024 by 512 points, 420 figures, 60 crystals that shine through |
| BATTLE | a maze with softened walls, floor and ceiling, 60 robots, 80 sparks |

It is the same game as our [Power Macintosh Benchmark](../power-macintosh/), so the results of the two can be compared. Everything is drawn by the processor, in 640 by 480 points and real colours, 30 pictures a second. Each scene lasts 11 seconds. **The game has no sound.**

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

Full runs in QEMU 11.1.2 on a computer gave the right number at full speed.

It has not been run in another emulator. An Anbernic RG35XX SP has no emulator for this computer.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with gcc-powerpc-linux-gnu 13, python3, numpy and Pillow. Builds on two computers gave the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, tables and letters were all made for our benchmark games. It isn't made or approved by the makers of the Amiga.

Parts by others that are linked into it:

- helper routines of the gcc compiler (libgcc, GPL with the runtime exception, which allows using them in programs with any license)
