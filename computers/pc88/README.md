# PC-88 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PC-88 Benchmark.d88](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/pc88/PC-88%20Benchmark.d88)** (341 KB, for an NEC PC-8801 mkII SR or later (V2 mode))

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.
Starting the computer comes before that.

**The emulator needs copyrighted system files that are not in this download: `n88.rom` and `disk.rom`, in the folder `quasi88` of the system folder.** We ran the game only with a small start file of our own
(in `source/testrom`; it does nothing but start a disk). **It is untested with the real files.**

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
| FLIGHT | 3.2 | hills made of lines (8 by 11 corners), six ships, clouds, explosions, sun |
| RACE | 3.0 | a bending road drawn line by line, 6 cars and 6 trees in many sizes, hills |
| CROWD | 2.8 | 48 figures that run and jump on moving floors, hills that move at another speed |
| BATTLE | 2.5 | a maze, one ray for each strip of the picture, 16 robots, up to 10 shots |

Sound: three voices of the sound chip. Each scene lasts 10.5 seconds at full speed and always has the same steps of the game, whatever the speed.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 3, 3, 2, 2. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `84B426FC`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: QUASI88 0.6.4 (commit f1a4c79), with our own start files.

Without any system file the game also ran there and gave the right CHECK, but with wrong colours: everything was blue and green.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.5 seconds from the first scene to the result page, full speed is 42, with at most 14 % of one processor core, in the core QUASI88, with our own start files.

It has not been run on a real computer yet. Nobody has listened to its sound yet.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "PC-88 Benchmark.d88"` on Ubuntu 24.04 with the packages sdcc 4.2.0, python3, python3-pil 10.2.0. This gives exactly the file above. Another version of the tools can give a slightly different file.
Add `-DPART=2` to repeat one scene (0 to 3) without an end, for measuring.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tune were all made for this game. No logo or program of the computer's maker is in it,
and the game isn't made or approved by NEC.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
