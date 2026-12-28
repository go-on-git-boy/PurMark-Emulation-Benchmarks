# Thomson MO5 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download Thomson MO5 Benchmark.m5](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/computers/thomson/Thomson%20MO5%20Benchmark.m5)** (64 KB, for a Thomson MO5 with a 64 KB cartridge)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. Starting the computer comes before that.

**No system file is needed:** the emulator brings its own. **Keep `MO5` or the ending `.m5` in the file name.** The emulator chooses the computer by it, and the TO models can't run the game.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated computer's own time, so it can't know how long a run really took. At full speed it is 42.5 seconds. (The result page says 42, which is a little too short.)

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SCORE | 42500 / your measured seconds. 42.5 seconds are full speed and a score of 1000. |
| FPS, LOWEST | Pictures a second in the computer's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above. The lowest are 2, 2, 2, 2. |
| CHECK | A number made from everything that moves and from the picture. **Version 2 has to show `28C2A2BF`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, or pictures that the emulator leaves out.

**The few pictures a second are what the slow original computer can draw. They don't mean that the emulator is slow.**

## Where it runs

A full run in RetroArch's official x86 core on a computer gave the right CHECK: Theodore v3.2 (commit 83d1fab).

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 43.3 seconds from the first scene to the result page, full speed is 42.5, with at most 14 % of one processor core, in the core Theodore.

It has not been run on a real computer yet.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, maze and tune were all made for this game. No logo or program of the computer's maker is in it,
and the game isn't made or approved by Thomson.

No library is linked in.
