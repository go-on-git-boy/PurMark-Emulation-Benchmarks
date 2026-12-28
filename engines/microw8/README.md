# MicroW8 Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download MicroW8 Engine Benchmark.uw8](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/microw8/MicroW8%20Engine%20Benchmark.uw8)** (167 KB, a cartridge for MicroW8)

No other file is needed.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **SAME RUN CHECK:** made from everything that moves. **Version 2 has to show `411AF5F0`**, and "as it should be". Another number means that the engine calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of MicroW8 0.2.2 and in our faster core for 64-bit ARM, in a simulated processor.

Version 2 took 42.2 seconds too, with at most 74 %, and showed the right check number.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by the maker of MicroW8.

No library is linked in.
