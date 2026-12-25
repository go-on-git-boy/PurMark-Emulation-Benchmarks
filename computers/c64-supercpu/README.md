# C64 SuperCPU Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download SuperCPU Benchmark.prg](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/c64-supercpu/SuperCPU%20Benchmark.prg)** (48 KB, for a Commodore 64 with the SuperCPU, a processor at 20 MHz)

LOAD and RUN it, or start it with VICE:

```sh
xscpu64 -autostartprgmode 1 "SuperCPU Benchmark.prg"
```

It also starts on a C64 without a SuperCPU, but is far too slow there. For that one there is the [C64 Benchmark](../c64-c128/).

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it does |
|---|---|
| FLIGHT | a land of lines that is made up on the way, three craft that turn, five clouds |
| RACE | a bending road, hills, three cars and three trees in four sizes |
| CROWD | 48 figures that run, jump and push on three floors |
| BATTLE | a maze, a ray for each strip of the picture, eight robots and their shots |

Sound: two voices, a bass and noise of the SID. With 60 pictures a second the clock leaves out every sixth tick, so that a run takes the same time. That is untested.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 16.6 in every scene. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `68B96126`.** Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in VICE 3.10 (xscpu64) on a computer gave the right number.

It has not been run in another emulator, or on a real computer. An Anbernic RG35XX SP has no emulator for this computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh "SuperCPU Benchmark.prg"` on Ubuntu 24.04 with cc65, python3 and Pillow. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Commodore or CMD.

Parts by others that are linked into it:

- helper routines of the [cc65](https://cc65.github.io/) compiler, under the [zlib license](cc65-LICENSE.txt)
