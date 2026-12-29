# Dingoo A320 Benchmark, version 2

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Dingoo A320 Benchmark.app](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/dingoo-a320/version-2/Dingoo%20A320%20Benchmark.app)** (1.8 MB, for the Dingoo A320 with its original system)

No system file is needed.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **GAME FPS, LOWEST:** pictures a second in the console's own time, **not the speed of the emulator**. They should be 30 everywhere.
- **SAME RUN CHECK:** made from the last picture of every scene. **Version 2 has to show `13BCAE70`**, and "as it should be". Another number means that the emulator calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of DingooEmu and in our faster core for 64-bit ARM, in a simulated processor. We know of no other emulator for it. A real console was not there to test it on, and may be slower.

It ran on one handheld, an Anbernic RG35XX SP with our own system, in our [faster core](https://github.com/go-on-git-boy/h700-core-pack): 42.3 seconds instead of 42.0, with at most 30 % of one processor core, and the right check number.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for our games. The game isn't made or approved by the makers of the Dingoo.

No library is linked in.
