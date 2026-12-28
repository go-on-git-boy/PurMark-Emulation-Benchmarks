# ScummVM Engine Benchmark, version 2

[All games of this group](../README.md) · [How to run a benchmark](../../README.md#how-to-run-a-benchmark)

**[Download ScummVM Engine Benchmark.zip](https://github.com/go-on-git-boy/PurMark-Emulation-Benchmarks/raw/main/engines/scummvm/ScummVM%20Engine%20Benchmark.zip)** (170 KB, for ScummVM)

Unpack it into a folder of its own and open `samnmax.000`. Don't rename the two files.

**About the file names:** this is our own game for the SCUMM engine. ScummVM knows games only by the names of their files, and this engine needs one of the names it knows. That is why the files are called like those of "Sam & Max Hit the Road", and why ScummVM shows that name and reports an unknown version. **Nothing of that game is in the files.** Don't put them into the folder of the real game.

It plays by itself, needs no button, and stays on its result page. At full speed it takes about **47 seconds** from the title page to the results.

**No watch is needed:** the game measures its own time.

![The title page, the four scenes and the result page](pictures.png)

## The result page

- **CHECK NUMBER:** made from the places of all figures in all 2,520 pictures. **Version 2 has to show `16116`.** Another number means that the engine calculated something differently.
- **SECONDS, SPEED:** real time for all four scenes together. The tune is the clock, because it goes on by itself when pictures are late. If ScummVM is set to "no music", the time is left out.
- **PICTURES A SECOND:** 60 at full speed.

The scenes stay the same within a version. **Compare only results of the same version**, and with the same settings of the emulator.

It can't show pictures that the emulator leaves out.

## Where it runs

A full run in RetroArch's official x86 core of ScummVM (December 2026) on a computer gave the right number. It showed 42.1 seconds and 100 %. The official arm64 core did so too, on a computer.

It ran on one handheld, an Anbernic RG35XX SP with our own system, with the right check number: 42.3 seconds from the first scene to the result page, full speed is 42, in ScummVM.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for any noncommercial use, not for sale. [Bundling](../../BUNDLING.md) with consoles and games is allowed.
The program, pictures, letters, tables, sounds and tune were all made for this game. The game isn't made or approved by the owners of SCUMM
or of Sam & Max.

[ScummC](https://github.com/jamesu/scummc) (GPL) is only a tool that puts the game into the engine's format. Nothing of it is in the files.
