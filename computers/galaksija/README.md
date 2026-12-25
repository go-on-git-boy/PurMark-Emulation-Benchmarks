# Galaksija Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Galaksija Benchmark.gal](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/galaksija/Galaksija%20Benchmark.gal)** (8 KB, for a Galaksija with 6 KB)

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
| FLIGHT | 2.9 | hills made of lines (8 by 7 corners), 4 ships |
| RACE | 2.9 | a bending road, 6 cars and your own, hills |
| CROWD | 2.9 | 16 figures that run and jump, hills behind |
| BATTLE | 2.3 | a maze, one ray for each strip of the picture, 8 robots |

Sound: none. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

- The file is a saved state (.gal) of the computer with the game in it, because the emulator starts only those by itself. The state was put together by pack.py, it holds nothing of the computer's ROM.
- The check number has only 4 digits. RIGHT or WRONG stands behind it.
- The picture is 64 by 45 blocks.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS | Pictures a second in the computer's own time, **not the speed of the emulator**. They should be the numbers above.|
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `3F95`** and "right". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: Galaksija 0.1.

In RetroArch switch on **Settings > Video > Synchronization > Sync to Exact Content Framerate (G-Sync, FreeSync)**. This core has no sound, so without the
setting the game can run faster than the real computer. In our run without it, and without screen synchronization (VSync), it did.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 41.9 seconds from the first scene to the result page, full speed is 42, with at most 15 % of one processor core, in the core Galaksija. NextUI's pause menu doesn't open in it there.

It has not been run on a real computer yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "Galaksija Benchmark.gal"` on Ubuntu 24.04 with the packages sdcc 4.2.0, python3, python3-pil 10.2.0. This gives exactly the file above. Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, maze were all made for this game. The text pages use the letters built into the computer. No logo or program of the computer's maker is in it,
and the game isn't made or approved by the makers of the Galaksija.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
