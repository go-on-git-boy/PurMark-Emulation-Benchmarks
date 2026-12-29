# Super Game Boy Benchmark, version 1

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Super Game Boy Benchmark.gb](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/sgb/version-1/Super%20Game%20Boy%20Benchmark.gb)** (128 KB, for the Super Game Boy)

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results.

No system file is needed.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it is 42.8 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4280 / your measured seconds.**
- **FPS, LOWEST:** Pictures a second in the console's own time, and the fewest in one second, **not the speed of the emulator**. They should be the numbers above (the lowest are rounded). Less means that the emulated console itself couldn't keep up.
- **Check number:** made from everything that moves. **Version 1 has to show `25293BC3`**, and "as it should be". Another number means that the emulator calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

They don't mean that the emulator is slow.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: mGBA 0.11, with its default options.

On one handheld, an Anbernic RG35XX SP with our own system, it ran with the right check number: 44.0 seconds from the first scene to the result page instead of 42.8, with at most 30 % of one processor core, in the core mGBA. It has not been run on a real console.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by Nintendo.

One part by others is linked into it: the multiply and divide helpers of the SDCC compiler, under the GPL with a linking exception, which allows
using them in programs with any license ([SDCC](https://sdcc.sourceforge.net/)).
