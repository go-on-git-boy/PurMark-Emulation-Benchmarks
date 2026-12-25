# PC-9821 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PC-9821 Benchmark.hdm](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/pc9821/PC-9821%20Benchmark.hdm)** (1.3 MB, a start disk for a NEC PC-9821 with a 486, 256 colours and 4 MB of memory)

No system file is needed.

- **RetroArch, Neko Project II kai:** set the core options "CPU Feature" to **Intel i486DX** and "CPU Clock Multiplier" to **30**, and start the core again. The preset is a slow 386, on which the run takes about eight times as long. That is the slow computer, not a slow emulator.
- **DOSBox-X:** `machine=pc98`, `memsize=8`, `cputype=486`, `cycles=fixed 60000`, then `boot "PC-9821 Benchmark.hdm"`.

For the older PC-9801 with 16 colours there is the [PC-98 Benchmark](../pc98/).

It plays by itself, needs no button, and stays on its result page. A run takes **about 48 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know
how long a run really took. At full speed it is 44 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | Steps a second | What it loads |
|---|---|---|
| FLIGHT | 7.0 | mountains and lakes from a map of heights with 512 by 512 places, 60 ships in any size |
| RACE | 6.2 | a bending road and grass from pictures, point by point, with haze, 18 cars and 40 trees |
| CROWD | 9.4 | the whole screen drawn anew from a garden of 1024 by 512 points, 56 figures, 10 crystals |
| BATTLE | 5.0 or 5.1 | a maze with textured walls, floor and ceiling, 28 robots, sparks |

Everything is drawn by the processor, in 640 by 400 points and 256 colours. Six voices of the sound chip play, and drums for those with the 86 sound board. Each scene lasts 11 seconds.

## The result page

| Name | Meaning |
|---|---|
| SCORE = 44000 / seconds | Divide 44000 by your measured seconds. 44 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 7, 6.2, 9.4 and 5. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `380B1F13`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of Neko Project II kai, and in DOSBox-X (2026.12.01).

It has not been run on a handheld or on a real computer. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/build.sh` on Ubuntu 24.04 with gcc 13, nasm, python3, numpy and Pillow. A second build from the source here gave exactly the same file.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, models, music, sounds and letters were all made for our benchmark games. It isn't made or approved by NEC.

No library is linked in.
