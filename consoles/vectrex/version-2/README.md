# Vectrex Benchmark, version 2

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download Vectrex Benchmark.vec](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/consoles/vectrex/version-2/Vectrex%20Benchmark.vec)** (32 KB, for the Vectrex)

**It says "© GCE 1983" at the start, but GCE didn't make it.** The console starts only cartridges that contain this line. It is the only text of the maker in the file, and it isn't true for this game: that was made in 2026 and has the license below.

It plays by itself, needs no button, and stays on its result page. A run takes **46 seconds** at full speed, from the title page to the results. The console's own title comes before that, for about 13 seconds.

No system file is needed: the emulator has the console's start program built in.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game knows only the emulated console's own time, so it can't know how long a run really took. At full speed it is 42 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **FPS:** fixed numbers. They are left out if a picture was late.
- **Check number:** made from everything that moves. **Version 2 has to show `EAA1D1A8`**, and "as it should be". Another number means that the emulator calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version.**

It can't show the real speed without a watch, pictures that the emulator leaves out, or faults in the picture itself.

They don't mean that the emulator is slow.

## Where it runs

Full runs in RetroArch's official x86 cores on a computer gave the right check number: VecX 1.2.

On one handheld, an Anbernic RG35XX SP with our own system, it ran to its result page in VecX, with the right check number and at most 19 % of one processor core. The time wasn't noted.

It has not been run on a real console yet.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The pictures, letters, tune and program were all made for this game. No start program or logo of the console's maker is in it, and the game isn't made or approved by the owners of the Vectrex.

No library is linked in. The compiler and assembler in `source` were made for these games too.
