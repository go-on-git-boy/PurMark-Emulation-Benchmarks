# iPod Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ipod-benchmark.bin](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/ipod/ipod-benchmark.bin)** (60 KB, for the iPod of 2004 (4th generation, gray screen), in the emulator Clicky)

**For emulators only. Don't write it onto a real iPod.** Start it in [Clicky](https://github.com/daniel5151/clicky) with:

```sh
clicky-desktop --hle=ipod-benchmark.bin --model=ipod4g --hdd=null:len=1GiB
```

No system file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | a land in perspective, 32 trees, 8 saucers, clouds, shots and explosions |
| RACE | a road with curves, trees and 12 cars |
| CROWD | 30 figures that push each other, sorted by depth |
| BATTLE | a walk through a maze, 40 rays for every picture, 4 robots |
| Sound | a melody, a bass and noise, made by the processor and played by the DMA |

The picture has 160 by 128 points in four shades of gray. Each scene has 168 steps with one picture each, 16 a second. A slow device takes longer for a run.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| FPS | Pictures in the worst second of each scene. Full speed shows 16 everywhere. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `D3827984`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Four full runs on a computer gave the right number in Clicky, which we built from its source of December 2026, at full speed.

It has not been run on a handheld or on a real iPod. Nobody has listened to its sound yet, and that computer had no sound device, so we don't know if Clicky plays it right.

<details>
<summary><b>Build</b></summary>

`bash source/ipod/build.sh ipod-benchmark.bin` on Ubuntu 24.04 with gcc-arm-none-eabi, libnewlib-arm-none-eabi and python3. This gives exactly the file above.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Apple.

Parts by others that are linked into it:

- a few small routines of the C library newlib ([its licenses](newlib-LICENSE.txt))
- libgcc, under the GPL with the runtime exception, which allows using it in programs with any license
