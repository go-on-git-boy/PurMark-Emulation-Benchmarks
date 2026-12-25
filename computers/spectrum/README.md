# Spectrum Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ZX Spectrum Benchmark.tap](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/spectrum/ZX%20Spectrum%20Benchmark.tap)** (23 KB, for a ZX Spectrum with 48 KB)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Starting the computer comes before that.

No system file is needed, the emulator brings its own.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's
own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

<details>
<summary><b>New in version 2</b></summary>

The one run draws about twice as much as in version 1, and there are no levels to choose. **Results of version 1 can't be compared.**

The load on the emulator stays about the same: the emulated processor was already busy all the time, so the new things are paid for with faster
drawing.

</details>

## The scenes

| Scene | Pictures a second | What it does |
|---|---|---|
| FLIGHT | 3.3 | hills made of lines (8 by 11 corners), six ships, clouds, explosions, sun |
| RACE | 3.1 | a bending road drawn line by line, 6 cars and 6 trees in many sizes, hills |
| CROWD | 2.9 | 48 figures that run and jump on moving floors, hills that move at another speed |
| BATTLE | 2.3 | a maze, one ray for each strip of the picture, 16 robots, up to 10 shots |

Sound: a tune with clicks from the loudspeaker, and with three voices on the sound chip of a 128 KB model. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

- The tape loads and starts by itself in Fuse. On a real computer type LOAD "".

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 3, 3, 2, 2. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `A3D5F97C`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: Fuse 1.6.0 (commit 17dc553).

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.0 seconds from the first scene to the result page, full speed is 42, with at most 9 % of one processor core, in the core Fuse.

It has not been run on a real computer yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "ZX Spectrum Benchmark.tap"` on Ubuntu 24.04 with the packages sdcc 4.2.0, python3, python3-pil 10.2.0. This gives exactly the file above. Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tune were all made for this game. No logo or program of the computer's maker is in it,
and the game isn't made or approved by the makers of the ZX Spectrum.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
