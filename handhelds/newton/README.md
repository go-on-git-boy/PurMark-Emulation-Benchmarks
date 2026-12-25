# Apple Newton Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Apple Newton Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/newton/Apple%20Newton%20Benchmark.zip)** (46 KB, for the pocket computers Apple Newton MessagePad 2000 and 2100 of 1997, in the emulator Einstein)

Unpack the zip and choose the file `717006` in the settings of [Einstein](https://github.com/pguyot/Einstein) as the ROM file. The other settings can stay as they are. No system file is needed.

**The file name belongs to another thing.** `717006` is the usual name of the Newton's own system. Ours holds only the game, no Newton OS and nothing of Apple's. **If you have a real file with this name, keep it, and don't put ours in its place.**

**For emulators only. Don't write it to a real Newton,** because it takes the place of the whole system, and it asks the emulator itself for picture and sound.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The scenes

| Scene | What it loads |
|---|---|
| FLIGHT | 40 aircraft over a land with trees and clouds |
| RACE | 30 cars on a street between houses, with lamps |
| CROWD | 30 figures and boxes that push each other |
| BATTLE | 80 balls, 200 sparks, 10 fires and 5 beams of light, one over the other |

The picture has 320 by 480 points in 16 grays. The computer's processor (StrongARM) draws the whole 3D picture alone. Every scene always has the same steps. When the machine is late, pictures are left out first, and only after that the run takes longer.

Einstein works out some of the processor's commands wrongly. The game goes around them.

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| REAL, LOWEST | Pictures in one real second, and the fewest in one second. Einstein runs as fast as the computer lets it, so these numbers measure your computer and the emulator, not a Newton. |
| THE RUN TOOK | Seconds, 42.0 to 42.2 at full speed. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `DD029536`** and "RIGHT". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs in Einstein (development version of December 2026) on two computers gave the right number. It is the same number as in our [Zaurus](../zaurus/), [Pocket PC](../pocket-pc/), [DoJa](../doja/) and [WIPI](../wipi/) benchmarks, because the same things move.

It has not been run on a handheld or on a real Newton. Nobody has listened to its sound yet, only its loudness was measured.

<details>
<summary><b>Build</b></summary>

`bash source/newton/build.sh 717006` on Ubuntu 24.04 with gcc-arm-none-eabi and python3. This gives exactly the file in the download.

</details>

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze, sounds and tune were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by Apple.

No library is linked in.
