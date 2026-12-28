# Game and Watch Core Benchmark, version 2

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Game and Watch Benchmark.mgw](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/game-and-watch/version-2/Game%20and%20Watch%20Benchmark.mgw)** (492 KB, for the emulator gw-libretro, called Game & Watch in RetroArch)

No other file is needed. It is only for this one emulator.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**No watch is needed:** the game reads the real clock, in whole seconds.

![The title page, the four scenes and the result page](pictures.png)

*The time and speed in this picture are from a run without a speed limit. At full speed it shows 42 seconds and 100 %.*

## The result page

- **PICTURES MADE:** always 630 in every scene.
- **REAL TIME:** whole seconds for all four scenes, by the real clock. 42 is full speed.
- **SPEED:** 4200 divided by that time. One second more or less changes it by 2 or 3 %.
- **CHECK:** made from everything that moves. **Version 2 has to show `7DD9A47B`**, and "as it should be". Another number means that the engine calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of gw-libretro 1.6.3 on a computer gave the right number. It showed 42 seconds and 100 %.

Version 2 ran on an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds from the first scene to the result page, full speed is 42, with at most 52 % of one processor core, in the core gw-libretro. Loading a saved state and "Restart" don't work there.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by Nintendo.

Nothing of the emulator or its games is in the file.
