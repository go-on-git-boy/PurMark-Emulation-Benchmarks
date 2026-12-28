# GameTank Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download GameTank Benchmark.gtr](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/gametank/GameTank%20Benchmark.gtr)** (32 KB, for the GameTank)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

No system file is needed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS, LOWEST:** Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above (the lowest are rounded). Less means that the emulated console itself couldn't keep up.
- **Check number:** made from everything that moves. **Version 2 has to show `78A6F6DD`**, and "as it should be". Another number means that the emulator calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

They don't mean that the emulator is slow.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: GameTank 1.0.3.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 41.8 seconds from the first scene to the result page, full speed is 42, with at most 28 % of one processor core, in the core GameTank. It has not been run on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by the makers of the GameTank.

One part by others is linked into it: small helpers of the llvm-mos compiler, under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt).
