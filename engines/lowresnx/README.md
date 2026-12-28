# LowRes NX Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download LowRes NX Engine Benchmark.nx](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/lowresnx/LowRes%20NX%20Engine%20Benchmark.nx)** (47 KB, a program for LowRes NX)

No other file is needed. The emulator shows its own start picture for about 3 seconds first.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **CHECK:** made from everything that moves. **Version 2 has to show `4C432BD8`**, and "as it should be". Another number means that the engine calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of LowRes NX 1.2 on a computer gave the right number. The official arm64 core did so too, on a computer.

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.6 seconds from the first scene to the result page, full speed is 42, in LowRes NX.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by the maker of LowRes NX.

No library is in the file.
