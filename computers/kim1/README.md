# KIM-1 Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download KIM-1 Benchmark.kim](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/kim1/KIM-1%20Benchmark.kim)** (10 KB, a tape file for a KIM-1 with two cards by Micro Technology Unlimited, the picture card K-1008 and the memory card K-1016)

**The emulator needs the computer's own system file (6530-002.u2 and 6530-003.u3), which is copyrighted and not in this download.** We ran the game only with a small start file of our own (`source/testrom/mkstart.py`), which does nothing but start the game. **It is untested with the real file.**

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE = 42000 / seconds | Divide 42000 by your measured seconds. 42 seconds are full speed and a score of 1000. |
| GAME FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. Full speed shows 2.7, 2.9, 3.2 and 3.2. |
| SAME RUN CHECK | A number made from everything that moves. **Version 1 has to show `BF2367C3`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

**The few pictures a second are what the original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

Full runs in MAME 0.264 and MAME 0.289 on computers gave the right number. Start it with:

```sh
mame kim1 -sl1 mtuk1008 -sl2 mtuk1016 -autoboot_script "start in MAME.lua" -autoboot_delay 3
```

It was tried on an Anbernic RG35XX SP in MAME. At first the screen stayed black (MAME ran out of memory). With a repaired MAME it now starts, but a whole run hasn't been made.

It has not been run in another emulator, or on a real computer.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters and maze were all made for our benchmark games. No logo or program of the maker is in it, and the game isn't made or approved by the makers of the KIM-1.

Parts by others that are linked into it:

- helper routines of the [cc65](https://cc65.github.io/) compiler, under the [zlib license](cc65-LICENSE.txt)
