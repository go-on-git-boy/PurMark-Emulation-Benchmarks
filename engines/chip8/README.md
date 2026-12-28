# CHIP-8 Engine Benchmark, version 1

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download CHIP-8 Engine Benchmark.xo8](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/chip8/CHIP-8%20Engine%20Benchmark.xo8)** (63 KB, for emulators that know XO-CHIP, the largest kind of CHIP-8)

No other file is needed. An emulator for plain CHIP-8 can't run it.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **CHECK:** made from everything that moves. **Version 1 has to show `7204`**, and "as it should be". Another number means that the engine calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

With more it looks and lasts the same, with fewer it takes longer.

## Where it runs

A full run in RetroArch's official x86 core of JAXE on a computer gave the right number. The official arm64 core did so too, on a computer.

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.2 seconds from the first scene to the result page, full speed is 42, in JAXE.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game.

No library is in the file.
