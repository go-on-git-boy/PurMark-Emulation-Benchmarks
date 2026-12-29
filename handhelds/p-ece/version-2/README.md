# P/ECE Benchmark, version 2

[All games of this group](../../README.md) · [How to run a benchmark](../../../README.md#how-to-run-a-benchmark)

**[Download P-ECE Benchmark.pfi](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/handhelds/p-ece/version-2/P-ECE%20Benchmark.pfi)** (512 KB, for emulators of Aquaplus' P/ECE)

**Only for emulators: don't write this file into a real P/ECE.** It is a picture of the console's whole memory, so it would replace the console's system, and the game doesn't switch a real display on.

No system file is needed, because the game starts instead of the console's system.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**Take the time with a watch, from the start of the first scene (FLIGHT) to the result page.** The game can't see the real time, so it can't know how long a run really took. At full speed it is 42.0 seconds.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **Speed in per cent = 4200 / your measured seconds.**
- **SLOWEST SECOND:** the fewest pictures a second in each scene, in the console's own time, **not the speed of the emulator**. They should be 30 everywhere.
- **CHECK:** made from everything that moves and from every ray of the maze. **Version 2 has to show `54BA6B7B`**, and "as it should be". Another number means that the emulator calculated something differently.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show the real speed without a watch, or pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of piece-emu 0.3 on a computer gave the right number.

The emulator may keep a save file (`.srm`) beside the game. The game never writes to it.

By our calculation the emulator needs 118 % of one processor core of an Anbernic RG35XX SP, so it is too slow for full speed there.

It ran on one handheld, an Anbernic RG35XX SP with our own system, in our [faster core](https://github.com/go-on-git-boy/h700-core-pack): 42.3 seconds instead of 42.0, with at most 24 % of one processor core, and the right check number.

## License

[PolyForm Noncommercial 1.0.0](../../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for our games. The game isn't made or approved by Aquaplus.

No library is linked in.
