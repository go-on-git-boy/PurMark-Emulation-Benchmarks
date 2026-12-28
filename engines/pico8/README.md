# PICO-8 Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download PICO-8 Benchmark.p8](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/pico8/PICO-8%20Benchmark.p8)** (41 KB, a cartridge for PICO-8, as text)

No other file is needed.

It plays by itself, needs no button, and stays on its result page. A run takes **about 46 seconds** at full speed, from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated machine's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

| Name | Meaning |
|---|---|
| SPEED | 4200 / your measured seconds, in per cent. |
| PICTURES DRAWN OF 315 | How many of the 315 pictures of each scene the console asked for. PICO-8 leaves some out when it is too slow. Retro8 and FAKE-08 never do, so there it is always 315. |
| SAME RUN CHECK | A number made from everything that moves. **Version 2 has to show `E079A451`** and "as it should be". Another number means that the emulator calculated something differently. |

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show pictures that the emulator leaves out, or wrong pictures of a right calculation.

## Where it runs

Full runs on a computer gave the right number in RetroArch's official x86 core of Retro8, and in FAKE-08.

That is not a measurement, and Retro8 has not been run there. On that handheld, version 2 took 55.1 seconds in the core FAKE-08, which is 76 % speed, with at most 57 % of one processor core and the right check number. So the slowness comes from the emulator, not from too little power. Our [faster FAKE-08 core](https://github.com/go-on-git-boy/h700-core-pack/tree/main/cores/pico8-fake08) took 42.2 seconds there in its version 2, which is 99 % speed, and saved states work in it. Its version 1 took 42.7 seconds. Version 1 of the benchmark ran at full speed there in the core FAKE-08 (measured in its last three scenes).

It has not been run in the real PICO-8, for which we have no license. That one limits how much a program may calculate. By our estimate FLIGHT and BATTLE want more than it allows, so it would leave pictures out there.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, music and sounds were all made for this game. It isn't made or approved by the makers of PICO-8.

No library is in the file.
